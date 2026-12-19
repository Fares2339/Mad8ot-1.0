# Mad8ot 1.0 – Archive Manager

**A Lightweight Archiving Utility Built with 8086 Assembly**

Mad8ot is a DOS-based archiving utility developed using 8086 Assembly Language. It provides an interactive Windows Batch interface that allows users to create, inspect, and extract archives.

The project runs through a bundled DOSBox environment.

## Features

- **ARC Archive Creation:** Create ARC archives from selected TXT files.
- **Archive Listing:** Display archive contents and file information.
- **Archive Extraction:** Extract files from ARC archives.
- **ZIP Creation:** Generate ZIP archives using the Stored method.
- **RLE Support:** Run-Length Encoding functionality.
- **CRC32:** Checksum calculation and verification.
- **Interactive Menu:** Windows Batch-based interface.
- **Portable DOSBox:** Includes DOSBox executable and required supporting DLL files.

## Technologies

| Technology | Purpose |
|---|---|
| 8086 Assembly | Core archiving engine |
| Windows Batch | User interface and workflow |
| PowerShell | One command in the launcher that copies extracted files to the results folder |
| DOSBox | DOS execution environment |
| ARC | Archive format |
| ZIP | ZIP archive format |

## Project Structure

```text
Mad8ot/
├── README.md
├── docs/
├── dosbox/
│   ├── DOSBox.exe
│   ├── SDL.dll
│   ├── SDL_net.dll
│   └── dosbox.conf
├── src/
│   ├── ARC.ASM
│   ├── ARC.EXE
│   ├── *.INC
│   └── RUN_MAD8OT.BAT
└── testing/
```

## System Requirements

- Windows operating system with Windows PowerShell (included in Windows 10 and 11).
- No separate DOSBox installation is intended to be required.
- The project must remain extracted in its folder structure.

## How to Run

1. Download the project ZIP file from GitHub.
2. Extract the downloaded archive.
3. Open the extracted project folder.
4. Navigate to the `src` directory.
5. Run `RUN_MAD8OT.BAT`.
6. Select an operation from the main menu.
7. When DOSBox shows `Press any key to continue`, press a key. DOSBox closes by itself and the menu returns.

**Important:** Do not move individual files out of their original folders.

## Available Operations

| Option | Operation |
|---|---|
| 1 | Add Files to ARC |
| 2 | List Archive Contents |
| 3 | Extract Archive |
| 4 | Create ZIP Archive |
| 5 | Show Available Files |
| 6 | About Mad8ot |
| 0 | Exit |

## Command-Line Examples

```text
ARC A TEST.ARC FILE1.TXT
ARC L TEST.ARC
ARC X TEST.ARC
ARC Z TEST.ZIP FILE1.TXT
```

`ARC.EXE` returns exit code 0 on success and 1 when an error was reported (missing or invalid file, existing archive, damaged archive, wrong usage).

## Important Notes

- Archive filenames follow the DOS 8.3 naming convention.
- ZIP creation uses the Stored method without compression.
- The application currently focuses on TXT file selection through its Batch interface. The menu lists only `.TXT` files whose names use up to 8 letters, digits or underscores; other files are hidden or marked as not usable.
- Limits: files up to 18,000 bytes, at most 14 files per command, and a DOS command line shorter than 126 characters. The launcher checks these limits before starting; `ARC.EXE` refuses a command with more than 14 files.
- Existing archives and existing extracted files are never overwritten.
- During extraction, an entry whose stored name contains a path or other unsafe characters is skipped and counted as an error.
- The launcher uses a temporary DOSBox staging directory (`%SystemDrive%\MAD8OT_DOSBOX_STAGE`) and removes it when the operation finishes. DOSBox uses `dosbox\dosbox.conf` from the project instead of a configuration in the user profile.
- Portable operation has been tested after relocating the project folder on the development computer. Testing on additional Windows computers is still pending.

## Building from Source

`ARC.EXE` is built from `src\ARC.ASM` with Borland Turbo Assembler (TASM) and its linker.

1. Open `ARC.ASM`. The other `.ASM` and `.INC` files are included through it and must stay in the same folder.
2. Assemble and link. With the command-line tools this is `TASM ARC.ASM` followed by `TLINK ARC.OBJ`; the Turbo Assembler GUI performs the same two steps.
3. Confirm there are no assembler errors and place the resulting `ARC.EXE` in `src\`.

The code uses 8086 instructions only and the TASM `JUMPS` directive, so another assembler would need that line removed.

## Documentation

Additional technical documentation, the software testing report and the list of known issues are available in the `docs` directory.

## Project Information

- **Project:** Mad8ot Archive Manager (called madBot during development)
- **Version:** 1.0
- **Language:** 8086 Assembly
- **Interface:** Windows Batch
- **Environment:** DOSBox

---

**Mad8ot 1.0 – Simple, Lightweight, and Efficient Archiving.**
