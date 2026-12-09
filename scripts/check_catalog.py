#!/usr/bin/env python3
"""Reconcile the README catalog index with the category files in lists/.

Checks:
  * every README link into lists/ points at an existing file (missing links)
  * every lists/*.md file is linked from the README (unindexed category files)
  * no category file is linked more than once
  * the number of category files matches EXPECTED_CATEGORIES
  * the template total (top-level "- " bullets across category files) matches
    both EXPECTED_TEMPLATES and the "<N> list templates" claim in the README

Uses only the Python standard library. Paths resolve from the repository root
(the parent of this script's directory), so it can be run from any working
directory. Exit status is 0 when all checks pass and 1 otherwise.
"""

import argparse
import re
import sys
from pathlib import Path

EXPECTED_CATEGORIES = 9
EXPECTED_TEMPLATES = 54

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
CLAIM_RE = re.compile(r"\b(\d+)\s+list templates\b")
ITEM_RE = re.compile(r"^- \S")


def readme_list_links(readme: Path) -> list[str]:
    """Return README link targets that point into lists/, in order."""
    links = []
    for _, target in LINK_RE.findall(readme.read_text(encoding="utf-8")):
        target = target.split("#", 1)[0]
        if target.startswith("./"):
            target = target[2:]
        if target.startswith("lists/"):
            links.append(target)
    return links


def count_templates(path: Path) -> int:
    lines = path.read_text(encoding="utf-8").splitlines()
    return sum(1 for line in lines if ITEM_RE.match(line))


def check(root: Path) -> list[str]:
    problems = []
    readme = root / "README.md"
    lists_dir = root / "lists"

    if not readme.is_file():
        return [f"README not found: {readme}"]
    if not lists_dir.is_dir():
        return [f"lists directory not found: {lists_dir}"]

    links = readme_list_links(readme)
    files = sorted(p.relative_to(root).as_posix() for p in lists_dir.glob("*.md"))

    seen = set()
    for link in links:
        if link in seen:
            problems.append(f"duplicate README link: {link}")
        seen.add(link)
        if not (root / link).is_file():
            problems.append(f"missing link target: README links {link}, file does not exist")

    for f in files:
        if f not in seen:
            problems.append(f"unindexed category file: {f} is not linked from README")

    if len(files) != EXPECTED_CATEGORIES:
        problems.append(
            f"category file count {len(files)} != expected {EXPECTED_CATEGORIES}"
        )

    print("Category templates:")
    total = 0
    for f in files:
        n = count_templates(root / f)
        total += n
        print(f"  {f}: {n}")
    print(f"Total: {total} templates in {len(files)} category files")

    if total != EXPECTED_TEMPLATES:
        problems.append(f"template total {total} != expected {EXPECTED_TEMPLATES}")

    claim = CLAIM_RE.search(readme.read_text(encoding="utf-8"))
    if claim is None:
        problems.append('README does not state a "<N> list templates" total')
    elif int(claim.group(1)) != total:
        problems.append(
            f"README claims {claim.group(1)} list templates, counted {total}"
        )

    return problems


def main() -> int:
    default_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=default_root,
        help="repository root to check (default: %(default)s)",
    )
    args = parser.parse_args()

    problems = check(args.root.resolve())
    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("OK: README index matches category files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
