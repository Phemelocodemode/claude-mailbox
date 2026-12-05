"""Fill the mailbox request template with an id, subject and request text (HTML-escaped).

Usage:
    python -I fill.py --id MB-20261205-1 --subject "Monthly work summary" \
        --request-file request.txt --out path/to/index.html
"""

import argparse
import html
from datetime import date
from pathlib import Path

TEMPLATE = Path(__file__).with_name("template.html")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--subject", required=True)
    p.add_argument("--from", dest="sender", default="Claude Code")
    p.add_argument("--request-file", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()

    values = {
        "{{ID}}": a.id,
        "{{SUBJECT}}": a.subject,
        "{{FROM}}": a.sender,
        "{{DATE}}": f"{date.today().day} {date.today():%B %Y}",
        "{{REQUEST}}": a.request_file.read_text(encoding="utf-8").strip(),
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    for key, value in values.items():
        page = page.replace(key, html.escape(value))
    if "{{" in page:
        raise SystemExit("A placeholder was left unfilled.")

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page, encoding="utf-8")
    print(a.out)


if __name__ == "__main__":
    main()
