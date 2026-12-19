# Mad8ot 1.0 – Known Issues and Their Status

This list records the problems found during testing and how each one was handled. "Engine" items were verified with automated checks in DOSBox and with `TESTFIX.BAT` on the TASM build. Launcher items were verified by running the launcher on Windows.

## Problems found

| # | Problem | Area | Status | Verification |
|---|---|---|---|---|
| 1 | Extraction could write a file outside the target folder when an archive entry name contained a path | Engine | Fixed: unsafe names are skipped and counted as errors | Verified |
| 2 | More than 14 files, or a command cut by the 126-character DOS limit, was silently ignored | Engine and launcher | Fixed: the engine refuses more than 14 files and warns at the DOS limit; the launcher checks both before starting | Verified: engine checks, and in the launcher 15 files are refused and 14 are accepted |
| 3 | A failed `ARC A` left an empty archive that blocked the archive name | Engine | Fixed: an archive with no valid files is removed | Verified |
| 4 | The project name differed between files (`madBot` and `Mad8ot`) | All | Fixed: unified to Mad8ot in the source, the launcher and the documents; the GitHub repository is renamed separately | Verified: the rebuilt `ARC.EXE` shows `Mad8ot` in its banner |
| 5 | Exit code was 0 even when errors were reported | Engine | Fixed: exit code 1 on any reported error | Verified |
| 6 | Compression ratio showed `0%` for very compressible data | Engine | Fixed: a compressed entry shows at least `1%` | Verified |
| 7 | The menu listed files that it then rejected (names longer than 8 characters) | Launcher | Fixed: only usable files are listed; option 5 marks the others | Verified |
| 8 | DOSBox stayed open after the result was shown | Launcher | Fixed: DOSBox exits after the key press | Verified |
| 9 | Stray text at the end of `RUN_MAD8OT.BAT` | Launcher | Fixed | Removed from the file |
| 10 | The temporary staging folder was left behind, and DOSBox read a configuration from the user profile | Launcher | Fixed: the folder is removed after each run; `dosbox\dosbox.conf` is used | Verified |
| 11 | An over-long selection was cut by DOS without notice | Launcher | Fixed together with item 2 | The file-count check was exercised; the character-length check was not |
| 12 | The technical documentation listed two launcher files that do not exist | Documentation | Fixed | – |
| 13 | No build instructions | Documentation | Fixed: README and Technical Documentation, section 8.1 | – |
| 14 | The testing report had no recorded actual results | Documentation | Fixed: sections 4 and 5 of the report | – |
| 15 | Limitations were incomplete and PowerShell was not listed | Documentation | Fixed | – |
| 16 | `docs/README.MD` was outdated (a local development path, "install DOSBox") | Documentation | Fixed: replaced by a documentation index | – |
| 17 | Tables in `README.md` did not render because of blank lines between rows | Documentation | Fixed | – |
| 18 | An empty archive name returned to the menu without the error message that test UI-11 expects | Launcher | Fixed | Verified |
| 19 | Messages that end with `!` are displayed without it (for example `Invalid selection`), because the launcher uses delayed expansion | Launcher | Open: cosmetic, to be tidied together with the renaming | – |

## Design limits (not defects)

- Files up to 18,000 bytes; at most 14 files per command; DOS 8.3 names.
- ZIP archives are created only, with the Stored method; ZIP extraction is not supported.
- The menu works with `.TXT` files only.
- Existing archives and existing output files are never overwritten.

## Open verification items

- A test on a separate clean Windows computer.
- Review of the correspondence between the bundled SDL binaries and their source.
