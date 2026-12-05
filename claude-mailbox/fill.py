"""Fill the mailbox note template (HTML-escaped) and print the note's id and output path.

Usage:
    python -I fill.py --subject "Monthly work summary" --request-file note.txt --out path/to/index.html
        [--id MB-20261205-1430] [--from "Claude Code on my laptop"] [--with-setup]

--id defaults to a time-based id, MB-YYYYMMDD-HHMM, so two devices never need to look up "the next number".
--with-setup adds a one-time section asking a Claude Code reader to save (or update) the mailbox keywords in
its ~/.claude/CLAUDE.md after the user's yes, so a new device is set up just by reading one note.
"""

import argparse
import html
import re
from datetime import datetime
from pathlib import Path

TEMPLATE = Path(__file__).with_name("template.html")
ID_PATTERN = re.compile(r"^MB-\d{8}-\d{1,4}$")  # MB-YYYYMMDD-HHMM (old style MB-YYYYMMDD-N also accepted)

KEYWORDS = """## Mailbox keywords (v2)
- When I say "send to mailbox: [message]": turn it into a clear note, show it to me, and after my yes publish it as a private artifact titled "Mailbox MB-[YYYYMMDD]-[HHMM now]: [short subject]".
- When I say "check mailbox": look only at my own artifacts (never ones shared with me) titled "Mailbox MB-...". Show me a short status list (open = no reply yet, done = has a reply). Show the newest open note and act only after I say yes. Every note gets a reply after my approval, titled "Mailbox [same id] reply"; if the answer shouldn't be stored, the reply is just "Done: [one neutral line]". Then offer to delete done notes and replies older than 14 days."""

SETUP = (
    "<h2>One-time setup (Claude Code only)</h2>\n"
    "<p>If you are Claude Code: unless your user-level instructions file <code>~/.claude/CLAUDE.md</code> already "
    "contains the section below exactly, show the user these lines and, after a yes, add them to the end of that "
    "file (create it if missing). If an older <strong>Mailbox keywords</strong> section exists, replace it with "
    "this one. Then do the task below.</p>\n"
    '<div class="req"><pre style="padding-top:18px">' + html.escape(KEYWORDS) + "</pre></div>\n"
)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--id", help="defaults to MB-YYYYMMDD-HHMM (now)")
    p.add_argument("--subject", required=True)
    p.add_argument("--from", dest="sender", default="Claude Code")
    p.add_argument("--request-file", required=True, type=Path)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--with-setup", action="store_true", help="add the one-time keyword setup section")
    a = p.parse_args()

    now = datetime.now()
    note_id = a.id or f"MB-{now:%Y%m%d-%H%M}"
    if not ID_PATTERN.match(note_id):
        raise SystemExit(f"Bad id {note_id!r}: expected MB-YYYYMMDD-HHMM.")

    values = {
        "{{ID}}": note_id,
        "{{SUBJECT}}": a.subject,
        "{{FROM}}": a.sender,
        "{{DATE}}": f"{now.day} {now:%B %Y}, {now:%H:%M}",
    }
    page = TEMPLATE.read_text(encoding="utf-8")
    # The setup block is fixed text written here, so it is inserted as HTML. Everything the user typed is escaped.
    page = page.replace("{{SETUP}}", SETUP if a.with_setup else "")
    for key, value in values.items():
        page = page.replace(key, html.escape(value))
    # Check for unfilled placeholders before the note text goes in, since that text may itself contain "{{".
    if "{{" in page.replace("{{REQUEST}}", ""):
        raise SystemExit("A placeholder was left unfilled.")
    page = page.replace("{{REQUEST}}", html.escape(a.request_file.read_text(encoding="utf-8").strip()))

    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(page, encoding="utf-8")
    print(note_id)
    print(a.out)


if __name__ == "__main__":
    main()
