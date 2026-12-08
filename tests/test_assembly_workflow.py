"""Host-side tests for the Python wrapper's Assembly command routing.

These tests deliberately mock DOSBox. They do not claim to validate 8086
runtime behavior; the final DOSBox integration pass is separate.
"""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from gui import engine


class AssemblyWorkflowTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.inputs = self.root / "inputs"
        self.inputs.mkdir()
        self.arc_dir = self.root / "arc"
        self.zip_dir = self.root / "zip"
        self.results = self.root / "results"
        self.old = (engine.ARC_DIR, engine.ZIP_DIR, engine.RESULTS_DIR)
        engine.ARC_DIR, engine.ZIP_DIR, engine.RESULTS_DIR = (
            self.arc_dir, self.zip_dir, self.results
        )
        self.source = self.inputs / "HELLO.TXT"
        self.source.write_text("hello assembly\n", encoding="ascii")

    def tearDown(self) -> None:
        engine.ARC_DIR, engine.ZIP_DIR, engine.RESULTS_DIR = self.old
        self.temp.cleanup()

    def test_zip_create_dispatches_to_assembly_z(self) -> None:
        calls = []

        def fake_run(_self, args, _inputs, stage_root):
            calls.append(args)
            drive = stage_root / "C"
            drive.mkdir()
            archive = drive / "HELLO.ZIP"
            archive.write_bytes(b"assembly-created-zip")
            return engine.Result("ARC " + " ".join(args), "created\n"), {"HELLO.ZIP": archive}

        with patch.object(engine.Engine, "run", fake_run):
            result = engine.Engine(dosbox="mock").create("ZIP", "HELLO", [self.source])
        self.assertFalse(result.has_errors)
        self.assertEqual((self.zip_dir / "HELLO.ZIP").read_bytes(), b"assembly-created-zip")
        self.assertEqual(calls[0], ["Z", "HELLO.ZIP", "HELLO.TXT"])
        self.assertEqual(calls[1], ["L", "HELLO.ZIP"])
        self.assertTrue(result.command.startswith("ARC Z HELLO.ZIP"))

    def test_zip_list_dispatches_to_assembly_l(self) -> None:
        archive = self.zip_dir / "HELLO.ZIP"
        self.zip_dir.mkdir()
        archive.write_bytes(b"input")
        calls = []

        def fake_run(_self, args, inputs, _stage_root):
            calls.append((args, inputs))
            return engine.Result("ARC " + " ".join(args), "list\n"), {}

        with patch.object(engine.Engine, "run", fake_run):
            engine.Engine(dosbox="mock").list(archive)
        self.assertEqual(calls[0][0], ["L", "HELLO.ZIP"])

    def test_zip_extract_dispatches_to_assembly_x_and_copies_results(self) -> None:
        archive = self.zip_dir / "HELLO.ZIP"
        self.zip_dir.mkdir()
        archive.write_bytes(b"input")

        def fake_run(_self, args, _inputs, stage_root):
            drive = stage_root / "C"
            drive.mkdir()
            extracted = drive / "HELLO.TXT"
            extracted.write_text("extracted by assembly", encoding="ascii")
            return engine.Result("ARC " + " ".join(args), "ok\n"), {"HELLO.TXT": extracted}

        with patch.object(engine.Engine, "run", fake_run):
            result = engine.Engine(dosbox="mock").extract(archive)
        self.assertEqual(result.command, "ARC X HELLO.ZIP")
        self.assertEqual((self.results / "HELLO.TXT").read_text(), "extracted by assembly")

    def test_engine_source_has_no_python_zip_backend(self) -> None:
        source = (Path(engine.__file__)).read_text(encoding="utf-8").lower()
        self.assertNotIn("import zipfile", source)
        self.assertNotIn("zipfile.", source)

    def test_engine_limits_are_applied_to_zip_inputs_too(self) -> None:
        long_name = self.inputs / "TOO-LONG-NAME.TXT"
        long_name.write_text("x")
        with self.assertRaises(engine.EngineError):
            engine.Engine(dosbox="mock").create("ZIP", "LIMIT", [long_name])

    def test_batch_launcher_has_no_python_or_powershell_archive_backend(self) -> None:
        batch = (engine.PROJECT / "src" / "RUN_MADBOT.BAT").read_text(encoding="utf-8").lower()
        self.assertNotIn("powershell", batch)
        self.assertIn("arc !cmd! !ar! !files!", batch)
        self.assertIn('set \"dos_stage=%systemdrive%\\madbot_!random!_!random!\"', batch)
        self.assertIn("[2] list arc / zip archive", batch)
        self.assertIn("[3] extract arc / zip archive", batch)

    def test_batch_accepts_short_dos_83_archive_names(self) -> None:
        batch = (engine.PROJECT / "src" / "RUN_MADBOT.BAT").read_text(encoding="utf-8")
        self.assertIn('set "ARBASE=!AR:~0,-4!"', batch)
        self.assertIn('if not "!ARBASE:~8,1!"=="" goto BAD_ARCHIVE', batch)
        self.assertNotIn('if not "!AR:~8,1!"=="." goto BAD_ARCHIVE', batch)

    def test_listing_parser_reads_assembly_entry_line(self) -> None:
        entries = engine.parse_entries(
            "NAME          METHOD     ORIGINAL    PACKED  RATIO  CRC32\n"
            "HELLO.TXT     stored         13        13  100%  1234ABCD\n"
        )
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].name, "HELLO.TXT")
        self.assertEqual(entries[0].method, "stored")
        self.assertEqual(entries[0].crc, "1234ABCD")


if __name__ == "__main__":
    unittest.main()
