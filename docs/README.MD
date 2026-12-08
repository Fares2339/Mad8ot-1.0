# madBot 1.0 Documentation

madBot uses the 8086 Assembly executable as its sole archive-processing engine.

- ARC: custom ARC1 format with RLE/stored fallback and CRC32.
- ZIP: standard ZIP Stored method only (no DEFLATE/ZIP64).
- GUI: Tkinter front end; stages files and invokes DOSBox/ARC.EXE.
- Batch: independent Windows launcher; no Python or PowerShell dependency.

See the root [README](../README.md) for setup, usage, constraints, and the
separate final DOSBox integration-test plan. See `Project Technical
Documentation.txt` for architecture and implementation details.

**Important:** host-side Python tests mock DOSBox. They are not evidence that
the modified Assembly ZIP listing/extraction code has passed runtime testing.
