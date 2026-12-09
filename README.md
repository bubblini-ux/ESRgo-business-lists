# ESRgo construction business lists

54 list templates organized by business function.

- [Workforce](lists/workforce.md)
- [Projects](lists/projects.md)
- [Safety](lists/safety.md)
- [Materials](lists/materials.md)
- [Quality Control](lists/quality-control.md)
- [Finance](lists/finance.md)
- [Equipment](lists/equipment.md)
- [Compliance](lists/compliance.md)
- [Procurement](lists/procurement.md)

## Catalog check

Run `python3 scripts/check_catalog.py` (Python 3.9+, standard library only; works
from any directory). It confirms that every README link above points at an
existing file in `lists/`, that every category file is linked here, that there
are 9 category files, and that they hold 54 templates in total (one `- ` bullet
per template), matching the count stated at the top of this file. It prints any
missing links or unindexed category files and exits non-zero on failure. When
categories or templates are added, update this README and the
`EXPECTED_CATEGORIES` / `EXPECTED_TEMPLATES` constants in the script together.
Tests for the check itself: `python3 scripts/test_check_catalog.py`.

## Agent prompts

- [claude](prompts/claude/system-prompt.md)
- [cursor](prompts/cursor/system-prompt.md)
- [grok](prompts/grok/system-prompt.md)
