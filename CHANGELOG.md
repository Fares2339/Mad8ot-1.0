# Changelog

## 1.0 – Assembly-only archive workflow

- Set the 8086 Assembly executable as the sole ARC and ZIP archive-processing engine.
- ZIP uses standard Stored entries only; Python ZIP creation, listing, CRC checking, and extraction are not used.
- Updated the desktop GUI to dispatch ARC and ZIP create/list/extract operations through DOSBox.
- Updated the Batch launcher with ZIP list/extract support, per-run staging, and copy/error checks; removed the PowerShell extraction step.
- Added host-side tests for wrapper dispatch. DOSBox runtime verification remains a separate final validation stage.
