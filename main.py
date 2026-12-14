#!/usr/bin/env python3
"""Swap-the-Brackets Studio Product Formula.

Architecture: a slot registry. Every photographic decision is a named
Slot with a locked default; the template renders the slots as bracketed
fill-ins, and the worked example is produced by substituting concrete
values into the same skeleton, so template and example can never drift
apart. Validation enforces the contest gate before anything is written.
"""
import os
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Slot:
    name: str
    hint: str        # what the seller writes in the bracket
    example: str     # the filled value used in the worked example


# Order matters: this is the order the decisions appear in the prompt.
SLOTS = (
    Slot("PRODUCT", "material, colour, finish", "matte sage ceramic mug"),
    Slot("SURFACE", "", "pale oak board"),
    Slot("BACKGROUND", "pale", "warm-white"),
    Slot("LIGHTING", "large softbox 45° left, white fill right",
         "large softbox 45° left, white fill right"),
    Slot("ANGLE", "eye-level, slight 3/4 turn", "eye-level, slight 3/4 turn"),
    Slot("LENS", "85mm, f/8", "85mm, f/8"),
    Slot("STYLE", "clean premium catalogue", "clean premium catalogue"),
    Slot("ONE PROP", "", "scattered coffee beans"),
)

# The fixed skeleton around the slots: composition and quality locks that
# a seller never rewrites, which is what makes the formula reusable.
HEAD = "Studio e-commerce photo of "
MID_A = ", centred, filling 80% of frame, on "
MID_B = ", seamless "
MID_C = " backdrop, "
TAIL = (", crisp detail, true colour, soft shadow, 1:1 crop; "
        "no hands/clutter/text/watermark.")


def bracket(slot):
    return "[" + slot.name + (": " + slot.hint if slot.hint else "") + "]"


def render(values):
    """Join slot values into the fixed skeleton, in registry order."""
    by_name = dict(zip((s.name for s in SLOTS), values))
    return (
        HEAD + by_name["PRODUCT"] + MID_A + by_name["SURFACE"]
        + MID_B + by_name["BACKGROUND"] + MID_C + by_name["LIGHTING"]
        + ", " + by_name["ANGLE"] + ", " + by_name["LENS"]
        + ", " + by_name["STYLE"] + ", " + by_name["ONE PROP"] + TAIL
    )


def build_entry():
    template = render([bracket(s) for s in SLOTS])
    example = render([s.example for s in SLOTS])
    entry = ('TEMPLATE (swap [brackets] only): "' + template + '"\n'
             'EXAMPLE: "' + example + '"\n')
    validate(entry, template, example)
    return entry


def validate(entry, template, example):
    # Contest gate: 1..780 UTF-8 characters; brief: under 120 words.
    assert 1 <= len(entry) <= 780, len(entry)
    assert len(entry.split()) < 120, len(entry.split())
    # Every photographic decision is locked as a named slot.
    for decision in ("LIGHTING", "BACKGROUND", "ANGLE", "LENS", "STYLE"):
        assert "[" + decision in template, decision
    # The example resolves every slot: no brackets survive substitution.
    assert "[" not in example and "]" not in example
    assert all(s.example in example for s in SLOTS)
    # Reusability: template and example share the exact same skeleton.
    assert template.split("[")[0] == example.split("matte")[0]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.txt"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_entry())


if __name__ == "__main__":
    main()
