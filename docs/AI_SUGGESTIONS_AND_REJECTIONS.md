# Mad8ot 1.0 — AI Suggestions and My Decisions

**Project:** Mad8ot 1.0 — Archive Manager (8086 Assembly)
**Developer:** Fares Hany Barakat
**Name:** the project was called madBot during development; its final name is Mad8ot.
**Scope of this record:** the Mad8ot 1.0 source tree, including the corrections made after the review and testing session (Section 6)

## 1. Purpose and approach

This document records how I treated AI suggestions while building Mad8ot 1.0. I treated them as input to evaluate, not as instructions. For each topic I set the direction, compared the suggestion with the first-version goals and with what I could build and test, and then decided whether to accept it, limit it, or leave it out.

Decisions fall into four categories:

- **Accepted:** adopted in the submitted source or project structure.
- **Limited:** adopted in a restricted form that I chose.
- **Deferred / not implemented:** left out of version 1.0.
- **Rejected or corrected:** a suggestion or finding that I overrode or changed (Sections 6 and 8).
- **Pending:** not claimed as complete because my records do not show it.

I also set several working rules myself (Section 2), and they shaped every suggestion that followed.

## 2. Rules and constraints I set

These come from my development record and applied to all AI assistance:

1. **I must understand the code.** I did not want to receive a complete project without explanation, so I asked for the idea behind RLE and CRC32 before implementing them.
2. **No single large source file.** I required a modular structure so each part could be inspected separately.
3. **The format is mine.** I wanted the ARC structure to be project-defined, with its layout centralized instead of scattering numeric offsets.
4. **Small steps, real outputs.** I assembled and tested after each change, and I told the AI not to assume a test passed unless I supplied the result.
5. **Portable by design.** The launcher had to find the project relative to its own folder, and I wanted DOSBox bundled and tested from a copied folder.
6. **No unverified claims.** I decided to keep the limits of the project explicit (clean-PC test, SDL source/binary review) rather than claim they were done.
7. **Discuss before fixing.** When problems were found, I asked to go through them first and only then to change anything.
8. **My toolchain is the reference.** Every change has to work with the Turbo Assembler I use, and I verify it on my own build.
9. **One step at a time.** When several steps were given at once, I asked for one step per message.
10. **The project name is Mad8ot.** I decided it is applied everywhere at the end, not piece by piece.

## 3. Decisions by topic

| Topic | Suggestion / input | My decision | Evidence in Mad8ot 1.0 |
|---|---|---|---|
| Overall scope | Split the work into UI, file I/O, format, compression, checksum, listing/extraction, testing | **Accepted** the breakdown; I fixed the feature set (ARC + ZIP) | `README.md`, technical documentation |
| Source layout | Modular files with separate responsibilities | **Accepted**, and I had asked for it | `src/*.ASM`, `src/*.INC` |
| Archive format | A project-defined format with a signature and per-entry metadata | **Accepted** | `ARC1` signature; name, method, sizes, CRC32 per entry |
| RLE | Implement RLE, but be aware it can enlarge data | **Accepted** with a stored fallback | Method 1 only if the encoded length is smaller; otherwise method 0 |
| CRC32 | Store a CRC32 and recompute it on extraction; it is not cryptographic | **Accepted** | Mismatch gives `CRC ERROR - file not written` |
| ZIP | Limit ZIP to a defined subset in the first version | **Limited** (I wanted ZIP included, so I chose creation with Stored entries) | `ZIP_FMT.INC`, method 0 |
| Launcher | Batch menu using paths relative to the launcher, creating needed folders | **Accepted** | `RUN_MAD8OT.BAT` |
| DOSBox | Bundle it, with notices and source materials | **Accepted, with a caveat** | `dosbox/`, `THIRD_PARTY_NOTICES.txt`; source/binary review pending |
| Relocation test | A same-PC copy test does not replace a clean-PC test | **Accepted**; I ran the copy test and kept the clean-PC test as pending | Test used the copied folder's own `DOSBox.exe` |
| Test verification | A byte comparison is stronger than relying on a status message | **Accepted** | ZIP extracted by PowerShell, then `fc /b`: no differences |
| Repository content | README, docs, fixtures, `.gitignore` for generated output, third-party notices | **Accepted**; I cleaned the generated folders myself | `.gitignore` ignores `testing/results`, `testing/workspace`, `testing/zip_verify` |
| Pushing to GitHub | If the push is rejected, reconcile histories instead of force-pushing | **Accepted** (not needed; the push succeeded) | `git status -sb`: `master...origin/master` |

## 4. Accepted — what I did with each

### 4.1 Modular structure
I asked for the modular layout, then reviewed the responsibility of each file. The source is assembled through `ARC.ASM`.

### 4.2 ARC format
The entry layout is defined once in the data definitions and used by creation, listing, and extraction, which is what I asked for in the beginning.

### 4.3 RLE with a fallback
The encoder writes `[count][byte]` pairs (count up to 255). In the worst case the output is double the input, so the output buffer is `MAXFILE*2`. The archive routine selects RLE only when the result is smaller.

### 4.4 CRC32
The checksum is computed bit by bit with the reflected polynomial `EDB88320h` in two 16-bit words, and checked before an extracted file is written. I describe it in the documentation as error detection, not security.

### 4.5 Testing and verification
My recorded runs: ARC extraction of `PORTABLE.ARC` (OK, 21 bytes); ARC creation of `ADDTEST.ARC` (`stored 22 22 100% 96444B84`); ARC listing; ZIP creation and external verification; the copied-folder run. The Software Testing Report now records all 23 tests (TC-01 to TC-11 and UI-01 to UI-12). TC-01 to TC-04 and every UI result come from my own runs; TC-05 to TC-11 rest on the automated engine-level session that the AI ran, which the report labels separately.

## 5. Limited — ZIP support

I wanted real ZIP output in version 1.0, but chose a scope I could test: the local file header, file data, central directory, and end record, using the Stored method (method 0). I checked the result with PowerShell `Expand-Archive` and `fc /b`.

**Boundary:** Mad8ot 1.0 creates ZIP archives only. It does not extract them, does not compress them, and does not support every ZIP feature.

## 6. Review, testing and corrections

### 6.1 How the session worked

- I asked for an independent test of the project and sent my whole project with my own testing evidence. I asked to discuss several points before any testing started.
- The AI reviewed the code and documents and ran its own automated test session in its own environment. It reported its findings as a list.
- I went through the list and decided which items were problems, in which order they were handled, and under which constraints the fixes were made.
- The AI drafted the patches. I copied them into my source, built them with my Turbo Assembler, and ran the checks myself.

### 6.2 Who proposed and who decided

| Item | AI finding or proposal | My decision | Evidence |
|---|---|---|---|
| Project name | The banner text `mad8ot` was listed as a typo (problem 4) | **Rejected.** `Mad8ot` is the intended name. I decided to apply it everywhere at the end | Item 4 in `KNOWN_ISSUES.md`; the name was then unified |
| Order of work | Discuss and fix problem by problem; later, launcher first, then documents, then name and commit | **Changed.** I asked to discuss problems 1 to 6 first, and later to do everything that remained in one round | The sequence of my requests |
| Toolchain | The AI could build and test only with JWasm | **Constraint added.** Every change must work with my TASM, and my own build is the reference | Patches use 8086 instructions only and keep `JUMPS`; the check script gave 9 PASS on my build |
| Build instructions | Command-line `TASM` and `TLINK` steps | **Corrected.** I use the Turbo Assembler GUI, so the steps were redone for it | I built `ARC.EXE` with the GUI |
| Way of working | Several steps in one message | **Changed.** I asked for one step per message | The step-by-step session |
| Entry names with a path | Two options: clean the name, or skip the entry. The AI recommended skipping | **Accepted** the recommendation by asking it to proceed | `NameIsSafe`; crafted-archive check |
| More than 14 files | Refuse the whole command instead of dropping files silently, and warn at the DOS length limit | **Accepted** after seeing the result on my build | `Too many arguments (max 14 files). Nothing was done.`; check script |
| Failed add leaves an empty archive | Remove the empty archive, as ZIP already did | **Accepted** | `No valid files. ARC archive removed.` |
| Exit code | 0 for success, 1 for any error | **Accepted** | Check script |
| Ratio shown as `0%` | Show at least `1%` for a compressed entry | **Accepted** | `RUN255.BIN rle 255 2 1%` on my build |
| Launcher | List only usable files, check the limits, close DOSBox after the key press, use `dosbox\dosbox.conf`, remove the staging folder | **Accepted** and verified by running every menu option | UI-01 to UI-12; 15 files refused and 14 accepted; staging folder gone |
| Documents | Update the documents with the results and limits and add `KNOWN_ISSUES.md` | **Accepted** | `docs/` |

Where the AI proposed something and I accepted it, the table says so. I am not claiming to have rejected suggestions that I accepted.

### 6.3 Who ran what

- **My own runs:** the check script on my TASM build, the archive operations through the launcher, and every user interface test (UI-01 to UI-12), including the file-limit check with 13 temporary files that I created and then deleted.
- **AI-run session:** the automated engine-level checks listed in section 5 of the Software Testing Report (round trips, damaged archives, ZIP validation, exit codes). The report labels them separately.

## 7. Deferred or not implemented in Mad8ot 1.0

| Possible extension | Status | Reason / evidence |
|---|---|---|
| ZIP compression (e.g. DEFLATE) | Not implemented | The code writes method 0 and copies the data |
| ZIP extraction | Not implemented | The extraction command handles ARC only |
| Full ZIP compatibility | Not implemented | I limited ZIP to a documented subset |
| Files larger than 18,000 bytes | Deferred | `MAXFILE EQU 18000`; larger files are skipped with a message |
| Long file names | Not implemented | DOS 8.3 names |
| File types other than TXT in the menu | Deferred | The menu lists TXT files |
| Overwriting an existing archive | Not adopted | Creation refuses and reports `Archive already exists, not overwritten.` |
| Overwriting an existing extracted file | Not adopted | Extraction skips and reports `File already exists, skipped:` |
| Clean separate-PC test | Pending | Not recorded as completed |
| SDL binary/source correspondence review | Pending | Not recorded as completed |
| Name unified to Mad8ot in all files | Done | I decided to do it at the end of the session (Section 6) |
| Messages ending in `!` lose the `!` in the launcher (cosmetic) | Deferred | `KNOWN_ISSUES.md`, item 19 |

## 8. About "rejected" suggestions

My development record is a reconstructed summary, so it does not preserve a verbatim list of every AI proposal I declined. I did not want to invent one. For the first development phase, what the record and the source do show are the places where I chose a narrower or different direction from the general outline:

1. I chose to include ZIP in version 1.0 but limited it to creation with Stored entries.
2. I chose not to add DEFLATE or ZIP extraction.
3. I chose never to overwrite existing archives or extracted files.
4. I chose a fixed 18,000-byte file limit and DOS 8.3 names over unlimited sizes and long names.
5. I chose not to describe the project as fully verified or license-compliant before the pending reviews are done.

The review and testing session is fully recorded, so these are actual overrides and corrections:

1. I rejected the AI's classification of the banner text `mad8ot` as a typo. It is the intended project name.
2. I corrected the AI's assumption that I build from the command line. I use the Turbo Assembler GUI.
3. I changed the AI's proposed order of work, first by asking to discuss problems 1 to 6 before any fix, and later by asking for everything that remained to be done in one round.
4. I changed the way instructions are given: one step per message.

If I find specific AI suggestions from the first development phase that I declined or that did not work in my original chat history, I will add them here with their actual wording.

## 9. Reference sources I used

| Source | What I used it for |
|---|---|
| ZIP (file format) — https://en.wikipedia.org/wiki/ZIP_(file_format) | ZIP structure and the Stored method |
| Run-length encoding — https://en.wikipedia.org/wiki/Run-length_encoding | RLE concept and its limits |
| zip_file_format (GitHub Gist) — https://gist.github.com/freecnjet/2935879 | C structure layouts of ZIP local header, central directory, and end record |
| Cyclic Redundancy Check and Modulo-2 Division (GeeksforGeeks) — https://www.geeksforgeeks.org/dsa/modulo-2-binary-division/ | CRC as modulo-2 division, and error checking by remainder |

## 10. Conclusion

Mad8ot 1.0 follows a first-version scope that I defined: a custom ARC workflow with conditional RLE and CRC32 validation, plus ZIP creation using the Stored method, a Batch menu, and a bundled DOSBox runtime. AI suggestions were design input. I set the constraints, the project name and the order of the work, chose what to adopt, limit or correct, built the corrected program with my own TASM, ran the launcher tests, prepared the repository, and kept the unverified items marked as pending. Where the AI proposed and I accepted, this document says so.
