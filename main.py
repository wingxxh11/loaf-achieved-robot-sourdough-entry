"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough.

Writes the entry picture to /output/entry.png. Revision after the
first blind round: the tiny earnest kitchen robot keeps its flour-
handprinted cheeks and gingham apron and its one glowing amber eye
squinting with pride, but now both arms hoist a tilting board whose
oversized, hilariously lopsided sourdough sags heavily over the edge
and droops down beside its face, in a warmer, uncluttered kitchen.
It ships in this repository as entry.png (a 1024x1024 JPEG, inside
the gate's 1 MiB cap), and this program is the deterministic copier
the harness runs twice -- both runs write identical bytes. The gate
check below also rejects a square picture whose sides disagree, so
a stretched frame can never ship by accident.
"""

import os
import shutil
import struct
from pathlib import Path

GATE_MAX_BYTES = 1024 * 1024
GATE_MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG start-of-frame segment."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("entry picture is not a JPEG")
    i = 2
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack(">HH", data[i + 5 : i + 9])
            return width, height
        i += 2 + struct.unpack(">H", data[i + 2 : i + 4])[0]
    raise ValueError("no JPEG frame segment found")


def check_gate(data: bytes) -> None:
    """Fail loudly rather than write a gate-invalid picture."""
    if len(data) > GATE_MAX_BYTES:
        raise ValueError(f"picture {len(data)} B over the 1 MiB gate")
    width, height = jpeg_size(data)
    if width > GATE_MAX_SIDE or height > GATE_MAX_SIDE:
        raise ValueError(f"picture {width}x{height} over the 1024 gate")
    if width != height:
        raise ValueError(f"picture {width}x{height} is not square")


def main() -> None:
    here = Path(__file__).resolve().parent
    picture = here / "entry.png"
    check_gate(picture.read_bytes())
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(picture, out_dir / "entry.png")


if __name__ == "__main__":
    main()
