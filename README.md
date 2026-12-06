# madBot 1.1 – Archive Manager

**A hybrid archive manager combining an 8086 Assembly ARC engine with standard ZIP/DEFLATE support.**

madBot supports two archive formats with intentionally different backends:

- **ARC:** the original 8086 Assembly engine. It stores files or applies the project's lossless RLE compression when that makes the data smaller.
- **ZIP:** the desktop application creates standard ZIP archives using DEFLATE (method 8), lists entries, verifies CRC32, and extracts files. ZIP files can be opened by common ZIP utilities.

## Features

- Create, list, and extract ARC archives.
- RLE compression with stored fallback in the Assembly engine.
- Create DEFLATE-compressed ZIP archives.
- List and extract ZIP archives with CRC verification.
- ZIP extraction rejects path traversal entries and symbolic links.
- Import TXT files through the desktop GUI.
- ZIP operations do not require DOSBox.

## Technologies

| Technology | Purpose |
|---|---|
| 8086 Assembly | ARC archive format, RLE, CRC32, file I/O |
| DOSBox | Runs the 8086 executable |
| Python 3.9+ | Desktop GUI and ZIP backend |
| Tkinter | Desktop interface |
| `zipfile` / DEFLATE | Standard compressed ZIP support |
| Windows Batch | Legacy command-line launcher |

## Project structure

```text
madBot/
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
│   └── test_zip_backend.py
└── testing/
```

## Requirements

- Windows, macOS, or Linux for the desktop GUI.
- Python 3.9+ with Tkinter.
- DOSBox is required only for ARC operations. On Windows the project includes DOSBox; on macOS/Linux install DOSBox and let the GUI locate it.

## Run the desktop GUI

From the extracted project root:

```powershell
py gui\madbot_gui.py
```

Or:

```bash
python3 gui/madbot_gui.py
```

Use **Import…** to add TXT files, select one or more files, enter an archive name, and choose **Create .ARC** or **Create .ZIP**.

### ARC backend

- Runs `src/ARC.EXE` inside DOSBox.
- Uses the custom ARC1 format.
- Applies RLE only when the encoded data is smaller; otherwise stores the original bytes.
- Retains the Assembly engine's DOS 8.3 filename and 18,000-byte per-file limits.

### ZIP backend

- Uses Python's standard `zipfile` library and DEFLATE compression (ZIP method 8).
- Supports files larger than the Assembly limit and longer TXT filenames.
- Lists entries with original size, compressed size, ratio, and CRC32.
- Validates the finished archive before saving and validates CRCs before extraction.
- Extracts safely, rejecting path traversal and symbolic-link entries.
- Does not require DOSBox.

## Storage locations

- Input files: `testing/input`
- ARC archives: `testing/archives/ARC`
- ZIP archives: `testing/archives/ZIP`
- Extracted files: `testing/results`

## Legacy Assembly / Batch ZIP note

The low-level Assembly command `ARC Z` and the legacy `src/RUN_MADBOT.BAT` launcher are retained for compatibility. They still create ZIP **Stored** entries, which do not compress file data. Use the desktop GUI's **Create .ZIP** action for actual DEFLATE compression and ZIP extraction.

## Command-line Assembly examples

```text
ARC A TEST.ARC FILE1.TXT
ARC L TEST.ARC
ARC X TEST.ARC
ARC Z TEST.ZIP FILE1.TXT
```

The final command creates a valid ZIP Stored archive, not a DEFLATE-compressed archive.

## Run automated ZIP tests

From the project root:

```bash
python -m unittest discover -s tests -v
```

The ZIP tests do not require DOSBox. They cover DEFLATE compression, byte-for-byte extraction, CRC verification, long filenames, larger files, duplicate names and extraction paths, and path traversal rejection.

## Documentation

See `docs/Project Technical Documentation.txt` and the software testing report in `docs/` for implementation details and test coverage.

**Project:** madBot Archive Manager
**Version:** 1.1
