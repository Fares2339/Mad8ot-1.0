# madBot 1.1 – Archive Manager

**A hybrid archive manager with an 8086 Assembly ARC engine and a Python desktop GUI.**

## 1. Project Overview

madBot is a command-line archiving utility developed using 8086 Assembly Language.

The project provides basic file archiving operations, including creating archives, listing their contents, extracting files, and creating ZIP archives.

The ARC engine runs in DOSBox. The recommended Tkinter desktop GUI also provides a Python ZIP backend that works without DOSBox.

## 2. Features

- **Create ARC Archives:** Add files to an ARC archive.
- **List Archive Contents:** Display information about files stored in an archive.
- **Extract ARC Archives:** Extract files from existing ARC archives.
- **Create ZIP Archives:** Generate standard ZIP archives using DEFLATE (method 8).
- **List and Extract ZIP:** Verify CRCs, list entries, and safely extract ZIP files.
- **RLE Compression:** Support for Run-Length Encoding compression.
- **CRC32 Checksum:** Integrity checking using CRC32.
- **Desktop GUI:** Tkinter interface for ARC and ZIP workflows.
- **Legacy CLI:** Windows Batch launcher for the original Assembly commands.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| 8086 Assembly | ARC archive engine with RLE |
| Python 3.9+ | Desktop GUI and ZIP backend |
| Tkinter | Desktop interface |
| DOSBox | Runs the 8086 ARC engine |
| ZIP / DEFLATE | Standard compressed ZIP format |

## 4. System Requirements

- Windows, macOS, or Linux.
- Python 3.9+ with Tkinter.
- DOSBox is required only for ARC operations (Windows package includes it).

## 5. How to Run

1. Make sure DOSBox is installed.
2. Place the project files inside:

   `D:\asm\arc_split\src`

3. Make sure `ARC.EXE` exists in the project directory.
4. For the desktop application, run `py gui\madbot_gui.py` from the project root.
5. The legacy command-line launcher remains available at `src\RUN_MADBOT.BAT`.

## 6. Available Operations

| Option | Operation | Description |
|---|---|---|
| 1 | Add Files to ARC | Create an ARC archive |
| 2 | List Archive Contents | Display archive information |
| 3 | Extract Archive | Extract archived files |
| 4 | Create ZIP Archive | Create a ZIP archive |
| 5 | Show Available Files | Display available TXT files |
| 6 | About madBot | Display project information |
| 0 | Exit | Close the application |

## 7. Command-Line Usage

The archive engine supports the following commands:

### Create an ARC archive

`ARC A TEST.ARC FILE1.TXT`

### List archive contents

`ARC L TEST.ARC`

### Extract an ARC archive

`ARC X TEST.ARC`

### Create a ZIP archive

`ARC Z TEST.ZIP FILE1.TXT`

## 8. Important Notes

- Archive names should follow the DOS 8.3 naming convention.
- The Batch interface automatically adds the appropriate archive extension.
- The desktop GUI creates DEFLATE-compressed ZIPs and supports ZIP listing and extraction.
- The original `ARC Z` Assembly command and Batch launcher still create ZIP Stored entries; use the GUI for DEFLATE ZIPs.
- The ARC engine supports RLE compression.
- Existing archive files are not overwritten.
- ZIP extraction validates CRCs and rejects path traversal and symbolic-link entries. Existing files in the results folder are replaced and reported in the GUI.
- The Batch interface currently displays available TXT files for selection.

## 9. Project Information

**Project Name:** madBot Archive Manager
**Version:** 1.1
**Programming Language:** 8086 Assembly
**Execution Environment:** DOSBox
**Interface:** Windows Batch

---

**madBot 1.1 – Simple, Lightweight, and Efficient Archiving.**