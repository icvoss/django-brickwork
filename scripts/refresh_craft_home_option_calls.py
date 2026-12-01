#!/usr/bin/env python3
"""Compare tests/fixtures/craft_home_option_calls.json with an icvoss/brickwork template tree.

Run when vendoring a new icvoss/brickwork release (icvoss/django-brickwork#800):

    python scripts/refresh_craft_home_option_calls.py /path/to/django/templates

icvoss/brickwork validates every documented closed option inside its own template
through ``{% bw_options component="<own path>" axis=axis %}``. Each (template,
axis) it validates must be registered in ``appearance.COMPONENT_OPTIONS`` (or
served by a shared ``OPTION_VOCABULARIES`` axis), or the vendored template raises
"unknown appearance axis" at render time. This script lists the pairs the tree
calls that the fixture does not know, and the fixture pairs the tree dropped.
Add the new pairs to the fixture with their closed values read from the
template header, register them, and update ``source`` in the fixture.

Exits 1 when the fixture and the tree disagree. Stdlib only. It does not
modify anything and is not the template sync.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "craft_home_option_calls.json"
COMMENT = re.compile(r"\{% comment %\}[\s\S]*?\{% endcomment %\}")
CALL = re.compile(r'\{% bw_options component="([^"]+)"([^%]*)%\}')
KWARG = re.compile(r"\b([a-z_][a-z0-9_]*)=")


def scan(templates: Path) -> set[tuple[str, str]]:
    pairs: set[tuple[str, str]] = set()
    for path in sorted(templates.rglob("*.html")):
        body = COMMENT.sub("", path.read_text(encoding="utf-8"))
        for component, rest in CALL.findall(body):
            for axis in KWARG.findall(rest):
                pairs.add((component, axis))
    return pairs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    tree = scan(Path(argv[1]))
    recorded = json.loads(FIXTURE.read_text(encoding="utf-8"))["calls"]
    known = {(template, axis) for template, axes in recorded.items() for axis in axes}
    for template, axis in sorted(tree - known):
        print(f"new in tree, not in fixture: {template} {axis}")
    for template, axis in sorted(known - tree):
        print(f"in fixture, gone from tree: {template} {axis}")
    return 0 if tree == known else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
