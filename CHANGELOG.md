# Changelog

## 1.1 – ZIP DEFLATE and extraction

- Added real ZIP DEFLATE (method 8) creation in the desktop GUI.
- Added ZIP listing, CRC verification, and extraction.
- Added ZIP extraction checks against path traversal and symbolic-link entries.
- Removed DOS 8.3 and 18,000-byte Assembly restrictions from the GUI's ZIP path; ARC retains its original constraints.
- Kept the original 8086 ARC/RLE engine and legacy `ARC Z` Stored behavior unchanged.
- Added automated ZIP backend regression tests and updated project documentation.
