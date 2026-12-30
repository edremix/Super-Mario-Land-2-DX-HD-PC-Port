#!/usr/bin/env python3
"""Fail a generated static dispatch coverage check without reading any ROM.

Checks the actual generated C address/bank switch, not just metadata or the
presence of a function name. Can also check a ROM-free source snapshot ZIP.
"""
import argparse
import pathlib
import re
import sys
import tomllib
import zipfile

DEFAULT_MANIFEST = pathlib.Path(__file__).with_name("sml2-dx-dispatch-misses.toml")
ADDRESS_CASE = re.compile(r"\s*case\s+0x([0-9a-fA-F]{4})\s*:\s*$")
BANK_SWITCH = re.compile(r"\s*switch\s*\(bank\)\s*\{\s*$")
BANK_CALL = re.compile(
    r"\s*case\s+(\d+|0[xX][0-9a-fA-F]+)\s*:\s*"
    r"([a-zA-Z_]\w*)\s*\(ctx\)\s*;\s*break\s*;\s*$"
)


def load_targets(manifest):
    with pathlib.Path(manifest).open("rb") as handle:
        rows = tomllib.load(handle).get("miss", [])
    if not rows:
        raise ValueError("dispatch manifest contains no targets")
    result = set()
    for row in rows:
        bank, addr = row["bank"], row["addr"]
        if type(bank) is not int or type(addr) is not int or not (
            0 <= bank <= 255 and 0x4000 <= addr < 0x8000
        ):
            raise ValueError(f"unsupported target {bank!r}:{addr!r}; expected banked ROM address")
        result.add((bank, addr))
    return result


def iter_chunks(source, prefix):
    """Yield the emitted dispatcher chunks only; never extract a ZIP."""
    source = pathlib.Path(source)
    pattern = re.compile(re.escape(prefix) + r"_dispatch_chunk_\d+\.c$")
    if source.is_dir():
        for path in sorted(source.iterdir()):
            if path.is_file() and pattern.fullmatch(path.name):
                yield path.name, path.read_text(encoding="utf-8").splitlines()
    elif source.is_file() and zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as archive:
            for info in archive.infolist():
                name = pathlib.PurePosixPath(info.filename).name
                if not info.is_dir() and pattern.fullmatch(name):
                    yield info.filename, archive.read(info).decode("utf-8").splitlines()
    else:
        raise ValueError(f"expected generated source directory or source ZIP: {source}")


def inspect_dispatch(source, targets, prefix="SML2_DX"):
    """Return exact per-target matches as (chunk, line number, function)."""
    matches = {target: [] for target in targets}
    address_blocks = {target[1]: [] for target in targets}
    chunks = 0
    for name, lines in iter_chunks(source, prefix):
        chunks += 1
        addr = None
        bank_switch = False
        for number, line in enumerate(lines, 1):
            if (address := ADDRESS_CASE.fullmatch(line)) is not None:
                addr = int(address.group(1), 16)
                bank_switch = False
                continue
            if addr not in address_blocks:
                continue
            if BANK_SWITCH.fullmatch(line):
                bank_switch = True
                address_blocks[addr].append((name, number))
                continue
            if bank_switch and line.strip() == "}":
                bank_switch = False
                addr = None
                continue
            if bank_switch and (call := BANK_CALL.fullmatch(line)) is not None:
                token = call.group(1)
                bank = int(token, 16 if token.lower().startswith("0x") else 10)
                target = (bank, addr)
                if target in matches:
                    matches[target].append((name, number, call.group(2)))
    if not chunks:
        raise ValueError(f"no {prefix}_dispatch_chunk_*.c in {source}")
    for addr, blocks in address_blocks.items():
        if len(blocks) > 1:
            raise ValueError(f"ambiguous generated dispatcher: multiple bank switches for {addr:04X}")
    return matches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="generated source directory or ROM-free source snapshot ZIP")
    parser.add_argument("--prefix", default="SML2_DX", help="generated C prefix (default: SML2_DX)")
    parser.add_argument("--manifest", type=pathlib.Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args(argv)
    try:
        matches = inspect_dispatch(args.source, load_targets(args.manifest), args.prefix)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    failed = False
    for (bank, addr), entries in sorted(matches.items()):
        if len(entries) != 1:
            failed = True
            print(f"MISSING/AMBIGUOUS STATIC TARGET {bank:03X}:{addr:04X} ({len(entries)} bank cases)", file=sys.stderr)
        else:
            chunk, line, function = entries[0]
            print(f"STATIC TARGET {bank:03X}:{addr:04X} -> {function} ({chunk}:{line})")
    if not failed:
        print("Generated static dispatch coverage passed; gameplay and packaged binary still require validation.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
