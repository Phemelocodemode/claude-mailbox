"""Fill the mailbox request template with an id, subject and request text (HTML-escaped).

Usage:
    python -I fill.py --id MB-20261205-1 --subject "Monthly work summary" \
        --request-file request.txt --out path/to/index.html [--with-setup]

--with-setup adds a one-time section asking a Claude Code reader to save the two mailbox keywords to its
~/.claude/CLAUDE.md (after the user's yes), so a new device is set up just by reading one note.
"""

import argparse
import html
from datetime import date
from pathlib import Path

TEMPLATE = Path(__file__).with_name("template.html")

KEYWORDS = """## Mailbox keywords
- When I say "check mailbox": find my own artifacts (never ones shared with me) titled "Mailbox MB-...". Show me the newest note with no reply yet, or any reply. Act only after I say yes. Publish any answer, after my approval, as "Mailbox [same id] reply".
- When I say "send to mailbox: [message]": turn it into a clear note, show it to me, and after my yes publish it as a private artifact titled "Mailbox MB-[today as YYYYMMDD]-[next number for today]: [short subject]"."""

SETUP = (
    "<h2>One-time setup (Claude Code only)</h2>\n"
    "<p>If you are Claude Code and your user-level instructions file <code>~/.claude/CLAUDE.md</code> does not "
    "already contain a section called <strong>Mailbox keywords</strong>, show the user these lines and, after a "
    "yes, add them to the end of that file (create it if missing). Then do the task below.</p>\n"
    '<div class="req"><pre style="padding-top:18px">' + html.escape(KEYWORDS) + "</pre></div>\n"
)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    p.add_argument("--subject", required=True)
    p.add_argument("--from", dest="sender", default="Claude Code")
    p.add_argument("--request-file", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--with-setup", action="store_true", help="add the one-time keyword setup section")
    a = p.parse_args()

    values = {
        "{{ID}}": a.id,
        "{{SUBJECT}}": a.subject,
        "{{FROM}}": a.sender,
        "{{DATE}}": f"{date.today().day} {date.today():%B %Y}",
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    # The setup block is fixed text written here, so it is inserted as HTML. Everything the user typed is escaped.
    page = page.replace("{{SETUP}}", SETUP if a.with_setup else "")
    for key, value in values.items():
        page = page.replace(key, html.escape(value))
    # Check for unfilled placeholders before the request text goes in, since that text may itself contain "{{".
    if "{{" in page.replace("{{REQUEST}}", ""):
        raise SystemExit("A placeholder was left unfilled.")
    request = a.request_file.read_text(encoding="utf-8").strip()
    page = page.replace("{{REQUEST}}", html.escape(request))

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page, encoding="utf-8")
    print(a.out)


if __name__ == "__main__":
    main()
