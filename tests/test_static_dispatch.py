Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#!/usr/bin/env python3
"""Run parser tests, and optionally the real recompiler on synthetic code.

Set GBRECOMP_TEST_BINARY to a compiled matching gbrecomp binary for the
integration regression. No Nintendo ROM or game assets are used.
"""
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from check_static_dispatch import inspect_dispatch, load_targets

FIXTURE = """void test(GBContext* ctx, uint16_t addr, uint8_t bank) {
    switch (addr) {
        case 0x4100:
            switch (bank) {
                case 41: func_29_4100(ctx); break;
                default: gbrt_note_dispatch_fallback(ctx, bank, addr); gb_interpret(ctx, addr); break;
            }
            break;
        case 0x4101:
            switch (bank) {
                case 29: func_1d_4101(ctx); break;
                default: gbrt_note_dispatch_fallback(ctx, bank, addr); gb_interpret(ctx, addr); break;
            }
            break;
    }
}
"""
TARGETS = {(41, 0x4100), (41, 0x4101)}


class StaticDispatchTests(unittest.TestCase):
    def test_exact_address_and_bank_required(self):
        with tempfile.TemporaryDirectory() as work:
            root = pathlib.Path(work)
            path = root / "synthetic_dispatch_chunk_0.c"
            path.write_text(FIXTURE, encoding="utf-8")
            result = inspect_dispatch(root, TARGETS, "synthetic")
            self.assertEqual(result[(41, 0x4100)][0][2], "func_29_4100")
            self.assertFalse(result[(41, 0x4101)])
            path.write_text(FIXTURE.replace("case 29: func_1d_4101", "case 41: func_29_4101"), encoding="utf-8")
            result = inspect_dispatch(root, TARGETS, "synthetic")
            self.assertEqual(result[(41, 0x4101)][0][2], "func_29_4101")

    def test_reads_dispatch_from_source_zip_without_extraction(self):
        with tempfile.TemporaryDirectory() as work:
            path = pathlib.Path(work) / "snapshot.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("Source/output/synthetic/synthetic_dispatch_chunk_0.c", FIXTURE)
            result = inspect_dispatch(path, TARGETS, "synthetic")
            self.assertEqual(len(result[(41, 0x4100)]), 1)
            self.assertFalse(result[(41, 0x4101)])

    def test_duplicate_address_switch_is_rejected(self):
        with tempfile.TemporaryDirectory() as work:
            root = pathlib.Path(work)
            for i in range(2):
                (root / f"synthetic_dispatch_chunk_{i}.c").write_text(FIXTURE, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ambiguous"):
                inspect_dispatch(root, TARGETS, "synthetic")

    def test_reported_target_manifest(self):
        path = pathlib.Path(__file__).resolve().parents[1] / "tools/sml2-dx-dispatch-misses.toml"
        self.assertEqual(load_targets(path), {(0x29, 0x6642), (0x0F, 0x682D), (0x01, 0x4672), (0x02, 0x4000), (0x0F, 0x6B8B), (0x02, 0x5398)})

    @unittest.skipUnless(os.environ.get("GBRECOMP_TEST_BINARY"), "matching gbrecomp binary not supplied")
    def test_real_generator_handles_overlapping_manual_entry(self):
        with tempfile.TemporaryDirectory() as work:
            root = pathlib.Path(work)
            rom = root / "synthetic.gb"
            # Original synthetic program; the alternate entry at +1 is inside
            # a three-byte load on the first path, and returns independently.
            image = bytearray([0xC9]) * 0x100000
            image[0x100:0x104] = bytes([0xC9, 0, 0, 0])
            image[0x134:0x144] = b"OVERLAPTEST" + bytes(5)
            image[0x143:0x150] = bytes(13)
            image[0x147], image[0x148], image[0x149] = 0x19, 0x05, 0
            image[0x14D] = (-sum(image[0x134:0x14D]) - 25) & 255
            at = 41 * 0x4000 + 0x100
            image[at:at+4] = bytes([0x01, 0x00, 0xC9, 0xC9])
            rom.write_bytes(image)
            exe = str(pathlib.Path(os.environ["GBRECOMP_TEST_BINARY"]).resolve())
            manifest = root / "subject-misses.toml"
            manifest.write_text("[[miss]]\nbank = 41\naddr = 0x4101\nhits = 1\n", encoding="utf-8")
            config = root / "subject.toml"
            config.write_text('[options]\ndispatch_misses = "subject-misses.toml"\n', encoding="utf-8")
            cases = (("baseline", []),
                     ("cli-seeded", ["--add-entry-point", "0x29:4101"]),
                     ("manifest-seeded", ["--config", str(config)]))
            for label, extra in cases:
                generated = root / label
                run = subprocess.run([exe, str(rom), "--no-scan", "--add-entry-point", "0x29:4100", *extra, "-o", str(generated)], capture_output=True, text=True, timeout=120)
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
                result = inspect_dispatch(generated, TARGETS, "synthetic")
                self.assertEqual(len(result[(41, 0x4100)]), 1)
                self.assertEqual(len(result[(41, 0x4101)]), 1 if extra else 0)


if __name__ == "__main__":
    unittest.main()

