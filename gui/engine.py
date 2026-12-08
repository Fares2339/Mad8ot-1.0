"""Python wrapper around the madBot 8086 engine (src/ARC.EXE).

It follows the same workflow as src/RUN_MADBOT.BAT:

* input files come from testing/input
* ARC archives are saved to testing/archives/ARC, ZIP archives to
  testing/archives/ZIP
* extracted files are copied to testing/results

Each operation copies ARC.EXE and the files it needs into a temporary,
space-free staging folder. ARC.EXE then runs inside DOSBox with no visible
window, and its output is captured.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT / "src"
ARC_EXE = SRC_DIR / "ARC.EXE"
TESTING_DIR = PROJECT / "testing"
INPUT_DIR = TESTING_DIR / "input"
ARC_DIR = TESTING_DIR / "archives" / "ARC"
ZIP_DIR = TESTING_DIR / "archives" / "ZIP"
RESULTS_DIR = TESTING_DIR / "results"

VERSION = "1.0"

# Limits taken from the assembly source.
MAX_FILE_SIZE = 18000  # MAXFILE in ARC.ASM
MAX_FILES = 14  # MAXTOK (16) minus the command and archive-name tokens
MAX_CMD_TAIL = 126  # a DOS command line holds 127 bytes including the CR

RUN_TIMEOUT = 60  # seconds before a hung DOSBox is killed

_OUT_LOG = "_MBOUT.LOG"
_RC_LOG = "_MBRC.LOG"
_STAGE_ONLY = {"ARC.EXE", _OUT_LOG, _RC_LOG}

_ARCHIVE_NAME_RE = re.compile(r"^[A-Za-z0-9_]{1,8}$")
_DOS_83_RE = re.compile(r"^[A-Za-z0-9_\-]{1,8}\.[A-Za-z0-9_\-]{1,3}$")
_ENTRY_RE = re.compile(
    r"^(?P<name>\S+)\s+(?P<method>stored|rle)\s+(?P<original>\d+)\s+"
    r"(?P<packed>\d+)\s+(?P<ratio>\d+%|-)\s+(?P<crc>[0-9A-Fa-f]{8})\s*$"
)

# Engine messages (see DATA.INC), grouped by how the GUI should show them.
ERROR_MARKERS = (
    "DOS error",
    "Unknown error",
    "not an ARC1 archive",
    "Unknown archive format",
    "ZIP method is not supported",
    "Unsupported ZIP",
    "Unsupported ZIP feature",
    "Unsafe or unsupported ZIP filename",
    "Archive already exists, not overwritten",
    "File too big",
    "ZIP archive is damaged",
    "archive is damaged",
    "CRC ERROR",
    "Files with errors",
    "No valid files",
    "Usage:",
)
WARNING_MARKERS = (
    "Cannot open:",
    "Duplicate file skipped",
    "already exists",
    "too big",
)

_DOSBOX_CONF = """\
[sdl]
fullscreen=false
[cpu]
cycles=max
[mixer]
nosound=true
[midi]
mpu401=none
mididevice=none
[sblaster]
sbtype=none
[gus]
gus=false
[speaker]
pcspeaker=false
tandy=off
disney=false
"""


class EngineError(Exception):
    """An operation could not be started (bad input, missing DOSBox...)."""


@dataclass
class Entry:
    name: str
    method: str
    original: int
    packed: int
    ratio: str
    crc: str


@dataclass
class Result:
    command: str
    output: str
    errorlevel: int = 0
    timed_out: bool = False
    entries: list[Entry] = field(default_factory=list)
    saved: list[Path] = field(default_factory=list)
    replaced: list[Path] = field(default_factory=list)  # saved over an existing file

    @property
    def has_errors(self) -> bool:
        return (
            self.timed_out
            or self.errorlevel != 0
            or any(m in self.output for m in ERROR_MARKERS)
        )

    @property
    def has_warnings(self) -> bool:
        return any(m in self.output for m in WARNING_MARKERS)


# --------------------------------------------------------------------------
# Validation
# --------------------------------------------------------------------------


def archive_name_problem(name: str) -> str | None:
    """Same rule as the batch menu: 1-8 letters, digits or underscores."""
    if not name:
        return "Enter an archive name."
    if len(name) > 8:
        return "Archive names can be at most 8 characters (DOS 8.3 names)."
    if not _ARCHIVE_NAME_RE.match(name):
        return "Archive names may only contain letters, digits and underscores."
    return None


def strip_archive_ext(name: str) -> str:
    name = name.strip()
    if name.upper().endswith((".ARC", ".ZIP")):
        name = name[:-4]
    return name


def input_file_problem(path: Path) -> str | None:
    """Why ARC.EXE can't take this file, or None if it can."""
    if not _DOS_83_RE.match(path.name):
        return "name is not DOS 8.3"
    if path.name.upper() in _STAGE_ONLY:
        return "reserved name"
    try:
        size = path.stat().st_size
    except OSError:
        return "cannot read"
    if size > MAX_FILE_SIZE:
        return f"over {MAX_FILE_SIZE} bytes"
    return None


def list_input_files() -> list[Path]:
    if not INPUT_DIR.is_dir():
        return []
    return sorted(
        (p for p in INPUT_DIR.iterdir() if p.is_file() and p.suffix.upper() == ".TXT"),
        key=lambda p: p.name.upper(),
    )


def list_archives() -> list[Path]:
    found = []
    for folder, ext in ((ARC_DIR, ".ARC"), (ZIP_DIR, ".ZIP")):
        if folder.is_dir():
            found += [p for p in folder.iterdir() if p.is_file() and p.suffix.upper() == ext]
    return sorted(found, key=lambda p: (p.suffix.upper(), p.name.upper()))


def ensure_dirs() -> None:
    for d in (INPUT_DIR, ARC_DIR, ZIP_DIR, RESULTS_DIR):
        d.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------------------------------
# DOSBox discovery
# --------------------------------------------------------------------------


def resolve_dosbox(path: str | os.PathLike) -> str | None:
    """Turn a user-picked path (an executable or a macOS .app) into an executable."""
    p = Path(path).expanduser()
    if p.suffix == ".app" and p.is_dir():
        macos = p / "Contents" / "MacOS"
        if macos.is_dir():
            for exe in sorted(macos.iterdir()):
                if exe.is_file() and os.access(exe, os.X_OK):
                    return str(exe)
        return None
    if p.is_file():
        return str(p)
    return None


def find_dosbox() -> str | None:
    candidates: list[Path | str] = []
    env = os.environ.get("MADBOT_DOSBOX")
    if env:
        candidates.append(env)
    if sys.platform == "win32":
        candidates.append(PROJECT / "dosbox" / "DOSBox.exe")
    elif sys.platform == "darwin":
        for apps in (Path("/Applications"), Path.home() / "Applications"):
            if apps.is_dir():
                candidates += sorted(
                    p for p in apps.iterdir()
                    if p.suffix == ".app" and "dosbox" in p.name.lower()
                )
    for name in ("dosbox", "dosbox-staging", "dosbox-x"):
        exe = shutil.which(name)
        if exe:
            candidates.append(exe)
    for c in candidates:
        exe = resolve_dosbox(c)
        if exe:
            return exe
    return None


# --------------------------------------------------------------------------
# Running ARC.EXE
# --------------------------------------------------------------------------


@contextmanager
def _staging_dir():
    """A temp folder whose path has no spaces (DOSBox mount needs that)."""
    root = Path(tempfile.mkdtemp(prefix="madbot_"))
    if " " in str(root) and sys.platform == "win32":
        shutil.rmtree(root, ignore_errors=True)
        base = Path(os.environ.get("SystemDrive", "C:") + "\\") / "MADBOT_DOSBOX_STAGE"
        base.mkdir(exist_ok=True)
        root = Path(tempfile.mkdtemp(prefix="run_", dir=base))
    try:
        yield root
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _snapshot(folder: Path) -> dict[str, tuple[int, int]]:
    return {
        p.name.upper(): (p.stat().st_size, p.stat().st_mtime_ns)
        for p in folder.iterdir()
        if p.is_file()
    }


def parse_entries(output: str) -> list[Entry]:
    entries = []
    for line in output.splitlines():
        m = _ENTRY_RE.match(line)
        if m:
            entries.append(
                Entry(
                    name=m["name"],
                    method=m["method"],
                    original=int(m["original"]),
                    packed=int(m["packed"]),
                    ratio=m["ratio"],
                    crc=m["crc"].upper(),
                )
            )
    return entries


class Engine:
    def __init__(self, dosbox: str | None = None):
        self.dosbox = dosbox or find_dosbox()

    # -- low level ---------------------------------------------------------

    def run(
        self, args: list[str], inputs: list[Path], stage_root: Path
    ) -> tuple[Result, dict[str, Path]]:
        """Stage inputs, run ARC.EXE once, return its result and changed files.

        The returned paths live inside stage_root, so copy them out before
        the staging folder is removed.
        """
        if not self.dosbox:
            raise EngineError("DOSBox was not found. Use 'Locate DOSBox…' to pick it.")
        if not ARC_EXE.is_file():
            raise EngineError(f"ARC.EXE was not found in {SRC_DIR}.")

        command = "ARC " + " ".join(args)
        if len(command) - 3 > MAX_CMD_TAIL:
            raise EngineError(
                "The command line is too long for DOS. Select fewer files."
            )

        drive = stage_root / "C"
        drive.mkdir()
        shutil.copy2(ARC_EXE, drive / "ARC.EXE")
        for src in inputs:
            shutil.copy2(src, drive / src.name.upper())
        before = _snapshot(drive)

        conf = stage_root / "madbot.conf"
        conf.write_text(_DOSBOX_CONF)

        cmd = [
            self.dosbox,
            "-conf", str(conf),
            "-c", f'mount c "{drive}"',
            "-c", "c:",
            "-c", f"{command} > {_OUT_LOG}",
            "-c", f"IF ERRORLEVEL 1 ECHO 1 > {_RC_LOG}",
            "-c", "exit",
        ]
        env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
        kwargs = {}
        if sys.platform == "win32":
            cmd.insert(1, "-noconsole")
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)

        timed_out = False
        try:
            subprocess.run(
                cmd,
                cwd=stage_root,
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=RUN_TIMEOUT,
                **kwargs,
            )
        except subprocess.TimeoutExpired:
            timed_out = True
        except OSError as exc:
            raise EngineError(f"Could not start DOSBox: {exc}") from exc

        out_path = drive / _OUT_LOG
        output = ""
        if out_path.is_file():
            output = out_path.read_bytes().decode("cp437").replace("\r", "")
        rc_path = drive / _RC_LOG
        errorlevel = 1 if rc_path.is_file() and rc_path.read_text().strip() else 0
        if timed_out:
            output += f"\nDOSBox did not finish within {RUN_TIMEOUT} seconds and was stopped.\n"
        elif not out_path.is_file():
            output = "DOSBox exited without running ARC.EXE (no output was captured).\n"
            errorlevel = 1

        after = _snapshot(drive)
        changed = {
            name: drive / name
            for name, stamp in after.items()
            if name not in _STAGE_ONLY and before.get(name) != stamp
        }
        result = Result(command=command, output=output, errorlevel=errorlevel, timed_out=timed_out)
        result.entries = parse_entries(output)
        return result, changed

    # -- operations --------------------------------------------------------

    def create(self, kind: str, name: str, files: list[Path], replace: bool = False) -> Result:
        """Create ARC (RLE) or ZIP (Stored) through the 8086 executable only."""
        kind = kind.upper()
        if kind not in {"ARC", "ZIP"}:
            raise EngineError("Archive type must be ARC or ZIP.")
        name = strip_archive_ext(name)
        problem = archive_name_problem(name)
        if problem:
            raise EngineError(problem)
        if not files:
            raise EngineError("Select at least one input file.")
        if len(files) > MAX_FILES:
            raise EngineError(f"ARC.EXE accepts at most {MAX_FILES} files at once.")
        for f in files:
            problem = input_file_problem(f)
            if problem:
                raise EngineError(f"{f.name}: {problem}.")
            if not f.is_file():
                raise EngineError(f"Cannot read input file: {f}")

        archive = f"{name.upper()}.{kind}"
        out_dir = ARC_DIR if kind == "ARC" else ZIP_DIR
        target = out_dir / archive
        out_dir.mkdir(parents=True, exist_ok=True)
        if target.exists() and not replace:
            raise FileExistsError(target)

        # The DOS engine refuses to overwrite. Keep the old archive recoverable
        # until the new archive has been created successfully.
        backup = None
        if target.exists():
            backup = target.with_name(target.name + ".madbot-backup")
            if backup.exists():
                backup.unlink()
            target.replace(backup)

        letter = "A" if kind == "ARC" else "Z"
        args = [letter, archive] + [f.name.upper() for f in files]
        try:
            with _staging_dir() as root:
                result, changed = self.run(args, files, root)
                staged = changed.get(archive)
                if staged is None or result.has_errors:
                    if backup and backup.exists():
                        backup.replace(target)
                    if not result.has_errors:
                        result.output += "\nThe Assembly engine did not produce the expected archive.\n"
                        result.errorlevel = 1
                    return result
                shutil.copy2(staged, target)
            if backup and backup.exists():
                backup.unlink()
            result.saved.append(target)
            result.command = f"ARC {letter} {archive} " + " ".join(f.name.upper() for f in files)
            result.output = (f"Created {archive} using 8086 Assembly "
                             f"({'RLE' if kind == 'ARC' else 'ZIP Stored'}).\n" + result.output)
            # Ask the Assembly engine to list the newly written archive so the
            # GUI receives metadata from the archive processor, not Python.
            listing = self.list(target)
            result.entries = listing.entries
            result.output += "\nAssembly listing of the new archive:\n" + listing.output
            if listing.has_errors:
                result.errorlevel = listing.errorlevel or 1
            return result
        except Exception:
            if backup and backup.exists() and not target.exists():
                backup.replace(target)
            raise

    def list(self, archive: Path) -> Result:
        if archive.suffix.upper() not in {".ARC", ".ZIP"}:
            raise EngineError("Only .ARC and .ZIP archives are supported.")
        if not _DOS_83_RE.match(archive.name):
            raise EngineError("Archive name must follow DOS 8.3 format.")
        with _staging_dir() as root:
            result, _ = self.run(["L", archive.name.upper()], [archive], root)
        return result

    def extract(self, archive: Path, dest: Path | None = None) -> Result:
        if archive.suffix.upper() not in {".ARC", ".ZIP"}:
            raise EngineError("Only .ARC and .ZIP archives are supported.")
        if not _DOS_83_RE.match(archive.name):
            raise EngineError("Archive name must follow DOS 8.3 format.")
        dest = dest or RESULTS_DIR
        with _staging_dir() as root:
            result, changed = self.run(["X", archive.name.upper()], [archive], root)
            changed.pop(archive.name.upper(), None)
            if changed and not result.has_errors:
                dest.mkdir(parents=True, exist_ok=True)
                for name, path in sorted(changed.items()):
                    target = dest / name
                    if target.exists():
                        result.replaced.append(target)
                        # Assembly refuses overwrites; this is a defensive guard.
                        continue
                    shutil.copy2(path, target)
                    result.saved.append(target)
        if result.saved:
            result.output += f"\nCopied {len(result.saved)} extracted file(s) to {dest}.\n"
        return result


