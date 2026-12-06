"""Regression tests for madBot's Python ZIP backend (no DOSBox required)."""
from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from gui import engine


class ZipBackendTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.inputs = self.root / "inputs"
        self.inputs.mkdir()
        self.output = self.root / "output"
        self.archive_dir = self.root / "archives"
        self.old_zip_dir = engine.ZIP_DIR
        engine.ZIP_DIR = self.archive_dir

    def tearDown(self) -> None:
        engine.ZIP_DIR = self.old_zip_dir
        self.temp.cleanup()

    def test_deflate_reduces_repetitive_file_and_round_trips(self) -> None:
        source = self.inputs / "RLETEST.TXT"
        source.write_bytes(b"A" * 10000)
        result = engine.create_zip("RLETEST", [source])
        archive = self.archive_dir / "RLETEST.ZIP"

        self.assertTrue(archive.is_file())
        self.assertEqual(result.entries[0].method, "deflate")
        self.assertLess(archive.stat().st_size, source.stat().st_size)
        with zipfile.ZipFile(archive) as zf:
            self.assertEqual(zf.getinfo("RLETEST.TXT").compress_type, zipfile.ZIP_DEFLATED)
            self.assertIsNone(zf.testzip())

        extracted = engine.extract_zip(archive, self.output)
        self.assertFalse(extracted.has_errors)
        self.assertEqual((self.output / source.name).read_bytes(), source.read_bytes())

    def test_zip_accepts_long_names_and_files_over_assembly_limit(self) -> None:
        source = self.inputs / "a-long-input-file-name.txt"
        source.write_bytes((b"madBot ZIP supports larger files\n" * 1000))
        result = engine.create_zip("LONGNAME", [source])
        self.assertEqual(result.entries[0].name, source.name)
        self.assertEqual(result.entries[0].method, "deflate")

    def test_rejects_duplicate_member_names_case_insensitively(self) -> None:
        a = self.inputs / "same.txt"
        b = self.inputs / "SAME.TXT"
        a.write_text("one")
        b.write_text("two")
        with self.assertRaises(engine.EngineError):
            engine.create_zip("DUPTEST", [a, b])

    def test_rejects_path_traversal_during_extraction(self) -> None:
        archive = self.root / "malicious.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("../escape.txt", "not allowed")
        with self.assertRaises(engine.EngineError):
            engine.extract_zip(archive, self.output)
        self.assertFalse((self.root / "escape.txt").exists())

    def test_rejects_duplicate_extraction_paths(self) -> None:
        archive = self.root / "duplicate.zip"
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("same.txt", "first")
            zf.writestr("SAME.TXT", "second")
        with self.assertRaises(engine.EngineError):
            engine.extract_zip(archive, self.output)
        self.assertFalse(self.output.exists())

    def test_list_reports_crc_and_deflate_method(self) -> None:
        source = self.inputs / "CHECK.TXT"
        source.write_text("checksum test " * 500)
        archive = engine.create_zip("CHECK", [source]).saved[0]
        listed = engine.list_zip(archive)
        self.assertFalse(listed.has_errors)
        self.assertEqual(listed.entries[0].method, "deflate")
        self.assertIn("CRC check: OK", listed.output)


if __name__ == "__main__":
    unittest.main()
