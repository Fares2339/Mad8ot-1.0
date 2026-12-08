# madBot 1.0 – 8086 Archive Manager

madBot is an archive manager whose archive-processing engine is written in 8086 Assembly and runs under DOSBox. Python provides the desktop GUI and stages files; Windows Batch provides an independent launcher.

## Archive formats

- **ARC:** the project's custom `ARC1` format, with RLE compression when it reduces the data and CRC32 integrity checks.
- **ZIP:** standard ZIP using **Stored** entries (method 0), with local file headers, central directory, EOCD, and CRC32. DEFLATE (method 8), ZIP64, encrypted entries, and data-descriptor entries are not supported by the Assembly engine.
- **ZIP list/extract:** performed by the same 8086 Assembly engine; the engine accepts supported Stored entries only.

## Important Assembly limits

The current engine is a DOS-era implementation, not a general-purpose modern archiver:

- Up to 14 input files per command.
- Maximum input size: 18,000 bytes per file.
- DOS 8.3 filenames; flat filenames only (no directory paths inside entries).
- ZIP supports Stored entries only; ZIP64 and large-file extensions are not supported.

The GUI and BAT must enforce these limits rather than silently routing around them. A ZIP produced by madBot is uncompressed, so it may be larger than its source files plus ZIP headers.

## Technologies

| Technology | Purpose |
|---|---|
| 8086 Assembly | ARC/ZIP creation, listing, extraction, CRC32 and file I/O |
| DOSBox | Executes `src/ARC.EXE` |
| Python 3 + Tkinter | Desktop interface and process/file staging only |
| Windows Batch | Independent command-line launcher; does not require Python |

## Project structure

```text
madBot-1.0-master/
├── README.md
├── docs/
├── dosbox/
├── gui/
│   ├── engine.py
│   └── madbot_gui.py
├── src/
│   ├── ARC.ASM
│   ├── ARC.EXE
│   ├── *.INC
│   └── RUN_MADBOT.BAT
├── tests/
└── testing/
```

## Requirements

- Windows for the included Batch launcher.
- DOSBox is required for every archive operation in both interfaces.
- Python 3 and Tkinter are required only for the desktop GUI.
- TASM/TLINK are required only when rebuilding the Assembly executable.

The included DOSBox distribution and its third-party notices/licenses must remain with the project when redistributed. See `THIRD_PARTY_NOTICES.txt` and the license files bundled under `dosbox/`.

## Run the GUI

From the project root:

```powershell
py gui\madbot_gui.py
```

Or:

```bash
python3 gui/madbot_gui.py
```

Import TXT files, select up to 14 valid DOS 8.3 files, enter an archive name (1–8 characters), then choose **Create .ARC** or **Create .ZIP**. Select an archive to list or extract it. Every archive operation invokes `src/ARC.EXE` through DOSBox.

## Run the Batch launcher

Double-click `src\RUN_MADBOT.BAT`, or run it from Command Prompt. It runs without Python, provides create/list/extract operations for ARC and ZIP, and copies outputs into the project's testing folders. DOSBox is bundled at `dosbox\DOSBox.exe`.

## Storage locations

- Input files: `testing/input`
- ARC archives: `testing/archives/ARC`
- ZIP archives: `testing/archives/ZIP`
- Extracted files: `testing/results`

## Assembly commands

Run from the directory containing `ARC.EXE`:

```text
ARC A TEST.ARC FILE1.TXT
ARC L TEST.ARC
ARC X TEST.ARC
ARC Z TEST.ZIP FILE1.TXT
ARC L TEST.ZIP
ARC X TEST.ZIP
```

## Tests and validation status

Run host-side wrapper tests with:

```bash
python -m unittest discover -s tests -v
```

These tests mock DOSBox and verify that the GUI engine dispatches ARC and ZIP operations to the Assembly command interface. They do **not** prove that the Assembly ZIP parser works at runtime. A separate final DOSBox integration pass is required for ARC/ZIP create, list, extract, CRC, compatibility with 7-Zip/WinRAR, GUI, and Batch behavior.

## License

No project-wide license is asserted by this README. Check the rights and license terms for all project files and third-party components before publishing or redistributing the repository.
