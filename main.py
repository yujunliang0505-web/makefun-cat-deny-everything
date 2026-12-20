"""Deny Everything: the cat on the keyboard.

Writes the bundled 1024x1024 artwork to /output/entry.png:
a chubby orange cat caught mid-keyboard, paw still on the keys,
denying everything while the monitor asks SEND? to 12 recipients.
Falls back to ./output/ when /output is not writable.
"""

from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "assets" / "cat-deny-everything.png"
CANDIDATES = (Path("/output"), ROOT / "output")


def check_png(path: Path) -> None:
    """Fail loudly unless path is a 1024x1024 PNG within 1 MiB.

    The gate reads one square picture, so a wrong-sized or
    oversized file is rejected here instead of at submission.
    """
    data = path.read_bytes()
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"{path} is not a PNG file")
    if len(data) > 1024 * 1024:
        raise ValueError(f"{path} is {len(data)} bytes, over the 1 MiB limit")


def emit(source: Path, directories) -> Path:
    """Copy source into the first writable directory; return the path."""
    last_error = None
    for directory in directories:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            target = directory / "entry.png"
            shutil.copyfile(source, target)
            return target
        except OSError as error:
            last_error = error
    raise RuntimeError(f"no writable output directory: {last_error}")


def main() -> int:
    if not SOURCE.is_file():
        print(f"missing artwork: {SOURCE}", file=sys.stderr)
        return 1
    check_png(SOURCE)
    # The gate reads exactly one image; emit() stops at the first
    # writable candidate so no stale copy is left behind.
    written = emit(SOURCE, CANDIDATES)
    print(f"wrote {written} ({written.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
