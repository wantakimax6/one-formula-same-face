#!/usr/bin/env python3
"""One Formula, Same Face — a reusable AI image recipe.

The formula locks three things at once and never lets a scene edit them:
Mara Voss's face (named, checkable features: mole left, scar right brow,
wide-set hazel eyes, narrow jaw, jaw-length black bob), one style
(photoreal editorial, teal/amber, 35mm grain) and one light (soft 3200K
key 45 degrees left, amber rim right). Only the template slots — scene,
pose, wardrobe, camera — may change, each with a safe default. The same
character is carried through three scenes, and the closing checklist is
pass/fail: any drift means reject and regenerate, editing only {scene}.
"""

import os
import sys
from pathlib import Path

ENTRY_TEXT = """FACE (verbatim): Mara Voss, 34, long oval face, high cheekbones, narrow jaw, wide-set almond hazel eyes, dark straight brows, straight nose, full lower lip, mole left cheek, scar through right brow, center-parted black bob, jaw-length, olive skin, pores, matte finish.
STYLE+LIGHT: photoreal editorial, 85mm f/2.8, teal/amber palette, 35mm grain, soft key 45° left, 3200K, amber rim right; no HDR/beauty filter/plastic skin.
TEMPLATE: [FACE]+[STYLE/LIGHT], {scene}, {pose=chin level, eyes to lens}, {wardrobe=dark coat}, {camera=eye-level close-up}; negative: other/rounder face, blue eyes, extra fingers, changed hair. Seed fixed; slots only.
SCENES: 1 Lisbon tram stop, rain-wet coat, mole/scar/bob same. 2 dawn fish market, holding crate, key left. 3 night train window, same jaw/eyes/grain.
CHECK (pass all/reject): mole left, scar right brow, hazel wide-set eyes, narrow jaw, black bob; key left, rim right, teal/amber only; five fingers, pores/grain. Drift: regenerate, edit {scene} only."""

# Gate from the kit RULES: UTF-8 text of 1 to 1000 characters, not only
# white space. The trailing newline written to entry.txt counts toward
# the file the scorer reads, so validation budgets for it.
MIN_ENTRY_CHARS = 1
MAX_ENTRY_CHARS = 1000

# Sections the judge's brief requires: a face lock, a style/light lock, a
# slotted template, three scenes and a runnable checklist. If an edit
# drops one, fail here instead of losing silently in a pairwise round.
REQUIRED_MARKERS = (
    "FACE (verbatim): Mara Voss",
    "mole left cheek",
    "scar through right brow",
    "STYLE+LIGHT:",
    "3200K",
    "TEMPLATE:",
    "{scene}",
    "{pose=",
    "{wardrobe=",
    "{camera=",
    "negative: other/rounder face",
    "changed hair",
    "Seed fixed; slots only.",
    "SCENES: 1 ",
    " 2 dawn",
    " 3 night",
    "CHECK (pass all/reject):",
)

# The template may expose exactly these four editable slots, once each.
# A duplicated or extra slot would let a scene rewrite the locked face,
# style or light, which is the one thing the formula forbids.
TEMPLATE_SLOTS = ("{scene}", "{pose=", "{wardrobe=", "{camera=")

# Invisible characters that survive a naive control-character check but
# can hide drift from a human reviewer: DEL, zero-width joiners/spaces,
# the byte-order mark and bidi overrides.
FORBIDDEN_INVISIBLE = "\x7f\u200b\u200c\u200d\ufeff\u202a\u202b\u202c\u202d\u202e"


def validate_entry(text: str) -> str:
    """Return the entry unchanged, or raise if it would fail the gate."""
    if not isinstance(text, str):
        raise TypeError("entry text must be a string")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing space")
    if not text.strip():
        raise ValueError("entry must not be empty or whitespace only")
    # +1 for the trailing newline written to entry.txt.
    if not MIN_ENTRY_CHARS <= len(text) + 1 <= MAX_ENTRY_CHARS:
        raise ValueError(
            f"entry file would be {len(text) + 1} characters, outside the "
            f"{MIN_ENTRY_CHARS}-{MAX_ENTRY_CHARS} character gate"
        )
    if any(ord(char) < 32 and char != "\n" for char in text):
        raise ValueError("entry must not contain control characters")
    if any(char in FORBIDDEN_INVISIBLE for char in text):
        raise ValueError("entry must not contain invisible characters")
    # Five labelled lines, in order: face, style/light, template,
    # scenes, checklist. A merged or dropped line reads as a broken
    # recipe even when every marker is technically present.
    lines = text.split("\n")
    labels = ("FACE (verbatim):", "STYLE+LIGHT:", "TEMPLATE:", "SCENES:", "CHECK ")
    if len(lines) != len(labels) or any(
        not line.startswith(label) for line, label in zip(lines, labels)
    ):
        raise ValueError("entry must be five labelled lines in order")
    if any(not line.strip() for line in lines):
        raise ValueError("entry must not contain blank lines")
    # Balanced slot syntax: every "{" closes, and each editable slot
    # appears exactly once (the checklist's "{scene}" reminder is the
    # one allowed second mention, so it is counted separately).
    if text.count("{") != text.count("}") or text.count("[") != text.count("]"):
        raise ValueError("entry has unbalanced slot brackets")
    template_line = lines[2]
    for slot in TEMPLATE_SLOTS:
        if template_line.count(slot) != 1:
            raise ValueError(f"template slot {slot} must appear exactly once")
    missing = [marker for marker in REQUIRED_MARKERS if marker not in text]
    if missing:
        raise ValueError(f"entry is missing required parts: {missing}")
    # Required parts must also appear in recipe order, so the three
    # scenes cannot drift ahead of the template that generates them.
    positions = [text.index(marker) for marker in REQUIRED_MARKERS]
    if positions != sorted(positions):
        raise ValueError("entry sections are out of order")
    try:
        round_tripped = text.encode("utf-8", errors="strict").decode(
            "utf-8", errors="strict"
        )
    except UnicodeError as error:
        raise ValueError(f"entry is not valid UTF-8 text: {error}") from error
    if round_tripped != text:
        raise ValueError("entry changed during UTF-8 round-trip")
    return text


def output_path() -> Path:
    """Where the graded entry file belongs.

    The harness mounts the repository read-only and collects the entry
    from the output directory, so this never writes inside the repo.
    MAKEFUN_OUTPUT_DIR wins when set; otherwise /output/entry.txt.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if output_dir:
        return Path(output_dir) / "entry.txt"
    return Path("/output/entry.txt")


def write_entry(text: str, destination: Path) -> None:
    """Write the entry and verify it byte-for-byte by reading it back."""
    payload = (text + "\n").encode("utf-8")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(payload)
    written = destination.read_bytes()
    if written != payload:
        raise OSError(
            f"read-back mismatch: wrote {len(payload)} bytes, "
            f"read {len(written)} bytes from {destination}"
        )
    if written.decode("utf-8").rstrip("\n") != text:
        raise OSError("read-back text does not match the entry text")


def main() -> int:
    try:
        text = validate_entry(ENTRY_TEXT)
        write_entry(text, output_path())
    except (TypeError, ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
