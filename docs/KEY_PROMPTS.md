# Mad8ot 1.0 — Key Development Prompts

**Project:** Mad8ot 1.0 — Archive Manager (8086 Assembly)
**Developer:** Fares Hany Barakat
**Name:** the project was called madBot during development; its final name is Mad8ot. Prompts are quoted as they were written at the time, so the older prompts use the old name.
**Scope of this record:** the Mad8ot 1.0 source tree, including the corrections made after the review and testing session (Part 2)

## 1. Scope and provenance

This document records the key prompts I used while developing Mad8ot 1.0, and, for each one, what I needed to understand, what I decided, and what appears in the submitted project.

**These are representative prompt formulations, not a verbatim export.** Part 1 (Prompts 1 to 14) is organized and lightly normalized from my reconstructed development conversation (`docs/AI_DEVELOPMENT_CONVERSATION.md`) and the project files. Part 2 (Prompts 15 to 23) comes from the later review and testing session; I wrote those messages in Egyptian Arabic and the English here is my translation. Where a prompt includes program output, that output is taken from the recorded test results.

I used the AI as a technical assistant for explanations, troubleshooting guidance, implementation guidance, and documentation. I defined the goals and constraints, decided which suggestions to adopt, ran the assembler, DOSBox, and the comparison commands myself, and interpreted their output. Before using the AI I also read outside material on the ZIP format, RLE, and CRC (see Section 5), and I used it to ask more specific questions.

### Who did what

| Area | My role | The AI assistant's role |
|---|---|---|
| Goals, scope and name | I defined the goals, the feature set (ARC and ZIP) and the project name | Suggested ways to keep the scope realistic |
| Concepts (RLE, CRC32, ZIP) | I read outside sources first and asked for explanations of what I needed to understand | Explained the concepts and their limits |
| Source code | I set the requirements and constraints (modular, my own format, TASM-compatible), then edited, assembled and reviewed the source | Gave implementation guidance; in the correction round it drafted the patches from my requirements, and I copied them into my source |
| Testing | I ran the tests through the launcher and DOSBox and reported the actual output; I ran the correction check script on my own TASM build | Proposed test cases and ran an additional automated engine-level session in its own environment (kept separate in the Testing Report) |
| Decisions | I decided what to adopt, limit, defer or reject, and the order of the work | Recommended options and explained their trade-offs |
| Documentation | I decided what the documents must contain and checked them against my own runs | Drafted and edited text from the project records |

## 2. Key prompts

### Prompt 1 — Define a realistic first-version scope
> I am developing an Assembly Language project using the 8086 architecture. I want to build an archive management utility called madBot 1.0. I want it to demonstrate practical Assembly programming, especially file handling and binary data processing. I also want to understand the implementation instead of simply receiving a complete project without explanation. Can we define a realistic first-version scope before writing the code?

- **What I needed to understand:** which parts of an archiver (format, compression, checksum, file I/O, UI) were realistic for a first version in Assembly.
- **My decision:** the project must include my own ARC format and ZIP creation, and I set the rule that I must understand each part rather than receive finished code.
- **In Mad8ot 1.0:** ARC create/list/extract, RLE, CRC32, and ZIP creation (Stored method).

### Prompt 2 — Support both ARC and a limited ZIP subset
> I want the program to support our own ARC format as well as ZIP. I understand that full ZIP compatibility may be too large for the first version, so I want a manageable implementation that can be tested reliably.

- **My decision:** keep ZIP in version 1.0, but limit it to a subset I could test.
- **In Mad8ot 1.0:** ZIP creation with the Stored method. ZIP extraction and ZIP compression are not implemented.

### Prompt 3 — Modular source structure
> I do not want all the Assembly code in one large file. I would prefer a modular structure so that each part has a clear responsibility and can be inspected separately. What division would make sense?

- **My decision:** separate files per responsibility.
- **In Mad8ot 1.0:** `ARC.ASM`, `MAIN.ASM`, `DATA.INC`, `CLI.INC`, `DISPLAY.INC`, `FILE_IO.INC`, `ARC_FMT.INC`, `ZIP_FMT.INC`, `RLE.INC`, `CRC32.INC`.

### Prompt 4 — A custom archive format with centralized definitions
> I want the archive structure to be ours. It should contain enough information to identify each file and recover it later. I also want the format definitions to be centralized rather than scattering numeric offsets throughout the code.

- **My decision:** the ARC format is project-defined, and its layout lives in one place.
- **In Mad8ot 1.0:** an `ARC1` signature and per-entry metadata (name, method, original size, packed size, CRC32).

### Prompt 5 — Understand RLE before implementing it
> I want to include RLE compression. Explain the idea first, including the cases where it may not reduce the file size. Reference I was reading: the Run-length encoding article on Wikipedia.

- **What I needed to understand:** a run is a count plus a value, and data without repeats can get larger.
- **My decision:** use RLE only when it actually makes the data smaller.
- **In Mad8ot 1.0:** the archive routine compares the RLE output length with the original length and stores the original bytes if RLE is not smaller (method 1 = RLE, method 0 = stored).

### Prompt 6 — Understand CRC32 and its limits
> I also want a CRC32 value so that extraction can verify the recovered file. Explain what it checks and what it does not prove. Reference I was reading: GeeksforGeeks, "Cyclic Redundancy Check and Modulo-2 Division".

- **What I needed to understand:** CRC is a remainder of modulo-2 division by a generator polynomial, used to detect accidental errors. It is not a cryptographic protection.
- **My decision:** verify CRC32 on extraction and describe it in the documentation as error detection only.
- **In Mad8ot 1.0:** CRC32 is stored per ARC entry and recomputed on extraction; on a mismatch the program reports `CRC ERROR - file not written`.

### Prompt 7 — Understand the ZIP structure
> I read about the ZIP file format and a C structure reference. Explain how the local file header, file data, central directory entry, and end-of-central-directory record fit together, so that I can write a Stored-only ZIP creator.

- **What I needed to understand:** a ZIP archive is a sequence of local entries (header + data), followed by a central directory and an end record. Stored means method 0, with no compression.
- **My decision:** write only those records, and document that nothing beyond them is supported.
- **In Mad8ot 1.0:** `ZIP_FMT.INC` writes those records with method 0.

### Prompt 8 — A menu launcher with relative paths
> I want the program to be usable through a simple menu rather than requiring the user to remember every command. I also want the launcher to locate the project relative to its own folder, so the project can be moved.

- **In Mad8ot 1.0:** `RUN_MAD8OT.BAT` (menu for add, list, extract, ZIP, show files, about, exit) that derives its paths from its own folder and creates working folders if they are missing.

### Prompt 9 — Bundled DOSBox and a copied-folder test
> The project should include its own DOSBox files so that a tester does not have to install DOSBox separately. I want to test the launcher from a copied folder, not just from the development directory.

- **My action:** I copied the full project to a different Desktop folder and ran it from there. The launcher used the `dosbox\DOSBox.exe` inside the copied folder and the list operation succeeded.
- **Limit I kept:** this was on the same computer, so it does not prove portability to another PC.

### Prompt 10 — Evidence-based testing process
> I want to work step by step. When we change a procedure, I want to assemble and test it before moving on. If an error appears, I will send the actual command output rather than guessing what happened. Do not assume a test passed unless I provide its result.

- **My decision:** conclusions come only from outputs I produce.
- **In Mad8ot 1.0:** the results marked "Developer run" in the Testing Report come from my own runs.

### Prompt 11 — ARC test reports (from my runs)
> I ran the launcher and selected extraction for `PORTABLE.ARC`; DOSBox displayed `Extracting PORTABLE.TXT / OK / 1 file, original 21 bytes`.
> I added `ADDTEST.TXT`; the program created `ADDTEST.ARC` and displayed `stored 22 22 100% 96444B84` (archive size 52 bytes).
> I ran `ARC L ADDTEST.ARC`; it listed `ADDTEST.TXT`, 22 bytes, 100%, CRC32 `96444B84`, one file.

- **What these show:** the create, list, and extract paths each worked on the tested files.

### Prompt 12 — Independent ZIP verification
> I created `ZIPTEST.ZIP`, extracted it with PowerShell `Expand-Archive` into the verification folder, and compared the original and extracted `ADDTEST.TXT` using `fc /b`. Result: `FC: no differences encountered`.

- **My decision:** verify my ZIP with a tool I did not write, instead of trusting my own code.

### Prompt 13 — Repository preparation
> I want to publish the project on GitHub. Before uploading it, I want the repository to be organized and understandable to someone who has never seen the project. Do not claim that uncompleted tests or licensing checks have passed.

- **My action:** I kept the sample ARC and ZIP archives and their inputs as fixtures, cleared generated contents from the results, workspace, extract, and zip_verify folders, and added a `.gitignore` for generated output.

### Prompt 14 — Third-party components and an external test
> The portable package includes DOSBox and its supporting SDL libraries. I want the repository to identify these as third-party components rather than presenting them as my original code. I want to keep that limitation explicit rather than claiming something we have not verified.
> I want a friend to test the project on another computer. I will not treat the project as fully verified until that test has been completed.

- **In Mad8ot 1.0:** `THIRD_PARTY_NOTICES.txt`, and the clean-PC test and the SDL source/binary correspondence review are stated as pending.
- **My action:** I initialized the repository, committed, and pushed to `https://github.com/Fares2339/Mad8ot-1.0` (the repository was named madBot-1.0 at that time and was renamed afterwards; `git status -sb` showed `master...origin/master`).

## Part 2 — Review, testing and corrections

### Prompt 15 — Ask for an independent review before submission
> I will send you my project. I want you to test it and tell me whether there are any problems, but before you start there are several points I want us to discuss first.

- **My decision:** I wanted an independent check before submitting, and I set the order: discuss first, then test.
- **In Mad8ot 1.0:** the review session that produced the findings list and `docs/KNOWN_ISSUES.md`.

### Prompt 16 — Get the findings as a list I can judge
> Test the project and tell me if you find any problems. Then make a list of the problems you found.

- **My role:** I went through the list item by item and decided which items were real problems and which were not (see Prompt 17).
- **In Mad8ot 1.0:** engine problems (entry names with paths, silent file dropping, empty archive left behind, exit code, ratio display), launcher problems and documentation problems.

### Prompt 17 — The project name, and discussing before fixing
> I want the project to be named Mad8ot everywhere, but we will settle that at the end. Second, I want us to discuss problems 1 to 6.

- **What I corrected:** the AI had listed the banner text `mad8ot` as a typo (problem 4). It is the intended name.
- **My decision:** the name is applied everywhere at the end, and the problems are discussed before any fix.
- **In Mad8ot 1.0:** problem 4 was withdrawn, and the name was unified across the source, the launcher and the documents at the end of the session.

### Prompt 18 — Check what is possible before committing
> Analyze all of problems 1 to 6, but before you start anything, will you be able to?

- **My decision:** I wanted the limits stated first. The AI could rebuild and test only with JWasm, not with TASM, so I decided that my own TASM build is the reference.

### Prompt 19 — Fix the problems under my toolchain constraint
> Solve the first six problems, and don't forget that I use TASM.

- **The options:** for entry names containing a path, the AI described two options (clean the name, or skip the entry) and recommended skipping; I told it to proceed, so the recommendation was accepted.
- **In Mad8ot 1.0:** problems 1, 2, 3, 5 and 6 were fixed in six source files (`DATA.INC`, `CLI.INC`, `MAIN.ASM`, `ARC_FMT.INC`, `ZIP_FMT.INC`, `DISPLAY.INC`). The patches were drafted by the AI under my constraint (8086 instructions only, `JUMPS` untouched); I applied them to my source.

### Prompt 20 — Applying and building the changes
> I copied the source files and replaced them, but I don't know the next step. Tell me what to do, in order.
> I use the Turbo Assembler GUI.
> Tell me the steps one at a time. I don't understand.

- **What I corrected:** the AI first assumed command-line TASM/TLINK. I told it I use the Turbo Assembler GUI, and I asked for one step per message.
- **My action:** I opened `ARC.ASM` in the Turbo Assembler GUI, assembled and built it (it reported success), prepared a separate test folder, and copied the new `ARC.EXE` into it.

### Prompt 21 — Check the corrections on my own build
> (I pasted the output of the check script from my DOSBox session.) 9 [PASS] and 0 [FAIL]; the last line shows `RUN255.BIN rle 255 2 1% F1762E81`.

- **My action:** I ran `TESTFIX.BAT` in DOSBox, from a separate folder, with the `ARC.EXE` built by my TASM, and then removed the old copy of `ARC.EXE` from the launcher's workspace.
- **In Mad8ot 1.0:** the corrections are verified on my own build.

### Prompt 22 — Finish everything that remained
> Solve all the problems now.

- **What I changed:** the AI suggested starting with the launcher, then the documents, then the name and the commit. I asked for everything that remained to be done in one round.
- **In Mad8ot 1.0:** an updated launcher, README, technical documentation, testing report and `docs/KNOWN_ISSUES.md`.

### Prompt 23 — Verify the launcher myself
> (I reported each screen.) Option 5 marks `PORTABLE_ADD_TEST.TXT` as not usable; the file list hides 1 file; entering 7 gives `Invalid selection`; DOSBox closed by itself; the folder `C:\MADBOT_DOSBOX_STAGE` was gone; 15 selected files were refused and DOSBox did not open; 14 files were accepted.

- **My action:** I ran every menu option and the invalid-input cases, created 13 temporary files for the file-limit check, and deleted them afterwards.
- **In Mad8ot 1.0:** user interface tests UI-01 to UI-12 are recorded in the Testing Report.

## 3. How the main parts work (checked against the submitted source)

I include this section so the record shows what the code does, not only what I asked for.

| Part | What it does in Mad8ot 1.0 |
|---|---|
| **RLE** (`RLE.INC`) | Writes pairs of `[count][byte]`. The count is capped at 255. Worst case (no repeats) the output is twice the input size, so the output buffer is sized `MAXFILE*2`. Decoding rejects a zero count and any output beyond the buffer limit. |
| **Method choice** (`ARC_FMT.INC`) | Method 1 (RLE) is used only when the encoded length is smaller than the file length; otherwise method 0 (stored). |
| **CRC32** (`CRC32.INC`) | Starts at `FFFFFFFF`, processes each byte bit by bit (8 shift/XOR steps) with the reflected polynomial `EDB88320h`, and inverts the result. The 8086 has 16-bit registers, so the 32-bit value is kept in two words (`crcLo`, `crcHi`). Each XOR with the polynomial is the XOR step of modulo-2 division described in the GeeksforGeeks article. |
| **Extraction check** (`ARC_FMT.INC`) | Recomputes CRC32 and compares with the stored value before writing the file. |
| **File limits** | `MAXFILE EQU 18000`; larger files are skipped with a message. |
| **Protection** | An existing archive is not overwritten; an existing output file is skipped; duplicates inside an archive are skipped. |
| **ZIP** (`ZIP_FMT.INC`) | Local header, data, central directory, end record, method 0 (Stored), CRC32 in the headers. Creation only. |
| **Entry-name check** (`ARC_FMT.INC`, `NameIsSafe`) | During extraction an entry is skipped (`Unsafe entry name - skipped`) if its name contains `\ / : * ? " < >` or `\|`, a control character or a space, starts with `.`, is empty, or has no terminating zero within 13 bytes. |
| **Argument limits** (`CLI.INC`, `MAIN.ASM`) | More than 14 files: nothing is done and the exit code is 1. A command tail that reaches 126 characters (the DOS limit) produces a warning. |
| **Empty result** (`ARC_FMT.INC`) | If no file could be added, the new ARC archive is removed, as ZIP already did. |
| **Exit code** (`MAIN.ASM`) | 0 on success and when help is shown; 1 when any error was counted. |
| **Ratio display** (`DISPLAY.INC`) | A compressed entry shows at least 1% (255 bytes packed to 2 is 0.78%); stored entries show 100%. |
| **Launcher** (`RUN_MAD8OT.BAT`) | Lists only `.TXT` files with usable 8.3 names, refuses more than 14 files or a command that is too long, closes DOSBox after the key press, uses `dosbox\dosbox.conf`, and removes `C:\MAD8OT_DOSBOX_STAGE` when finished. |

## 4. Prompt-to-artifact traceability

| Prompt | Related artifacts | Outcome |
|---|---|---|
| 1–2 Scope | `README.md`, `docs/Project Technical Documentation.txt` | First-version feature set |
| 3 Modular design | `src/*.ASM`, `src/*.INC` | One responsibility per module |
| 4 ARC format | `ARC_FMT.INC`, `DATA.INC` | Custom format |
| 5 RLE | `RLE.INC`, `ARC_FMT.INC` | RLE only when smaller |
| 6 CRC32 | `CRC32.INC`, `ARC_FMT.INC` | Checked before extraction |
| 7 ZIP | `ZIP_FMT.INC` | Stored ZIP creation |
| 8–9 Launcher, DOSBox | `RUN_MAD8OT.BAT`, `dosbox/` | Menu and bundled runtime |
| 10–12 Testing | `testing/`, `docs/Mad8ot 1.0 – Software Testing Report.txt` | Recorded results |
| 13–14 Publication | `README.md`, `THIRD_PARTY_NOTICES.txt`, GitHub repo | Documented repository |
| 15–16 Review | `docs/KNOWN_ISSUES.md` | Findings list |
| 17 Name | `docs/KNOWN_ISSUES.md` (item 4) | Name unified to Mad8ot at the end |
| 18–19 Corrections | `DATA.INC`, `CLI.INC`, `MAIN.ASM`, `ARC_FMT.INC`, `ZIP_FMT.INC`, `DISPLAY.INC` | Problems 1, 2, 3, 5, 6 fixed |
| 20–21 Build and checks | `ARC.EXE` built with TASM, `TESTFIX.BAT` | 9 PASS on my build |
| 22–23 Launcher and documents | `RUN_MAD8OT.BAT`, `README.md`, `docs/`, Testing Report | UI-01 to UI-12 recorded |

## 5. Reference sources I used

| Source | What I used it for |
|---|---|
| ZIP (file format) — https://en.wikipedia.org/wiki/ZIP_(file_format) | Overall ZIP structure and the Stored method |
| Run-length encoding — https://en.wikipedia.org/wiki/Run-length_encoding | The RLE idea, examples, and its limits |
| zip_file_format (GitHub Gist) — https://gist.github.com/freecnjet/2935879 | C structure layouts of the ZIP local file header, central directory entry, and end-of-central-directory record |
| Cyclic Redundancy Check and Modulo-2 Division (GeeksforGeeks) — https://www.geeksforgeeks.org/dsa/modulo-2-binary-division/ | CRC as modulo-2 division with a generator polynomial, and how a receiver checks for errors |

These were learning references. The Assembly implementation is specific to this project (16-bit registers, DOS file services), and the sources do not contain it.

## 6. Academic integrity statement

I developed Mad8ot 1.0 using AI assistance for explanation, troubleshooting guidance, implementation guidance, and documentation. The prompts above are representative formulations, not a verbatim chat export; those in Part 2 are my translations of messages written in Egyptian Arabic.

Requirements, scope decisions, the project name, the order of the work, running and interpreting tests, building with TASM, repository preparation, and publication were done by me. In the correction round the AI drafted the patches from my requirements and I applied, built and verified them on my own system. The Testing Report separates the results of my own runs ("Developer run") from an automated engine-level session that the AI ran in its own environment; I did not run those individual checks myself.

Only results supported by the project records are described as completed. The clean separate-PC test and the SDL source/binary review are still pending.
