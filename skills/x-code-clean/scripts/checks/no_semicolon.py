"""Checker: report semicolons in comment, docstring, and description text.

Rule: prose in a comment, docstring, or descriptive string uses commas and
periods. A semicolon means two clauses were compressed onto one line. That
shape is a rewrite signal, not a punctuation nit: either the second clause
is a real statement that deserves its own sentence, or it restates the code
and should be deleted. Both outcomes shrink the line, and keeping the
semicolon keeps the compression that made the line a problem.

Scope is text the extractor reports as a comment, docstring, or descriptive
string. A semicolon in program code is a statement separator (C, JS, Go)
or a rare Python multi-statement line. This skill never edits code, so code
semicolons are out of scope. Markdown and other doc prose are judged by the
soft subagent pass, report-only (GUIDE.md).

Exemptions are reported as flags, never dropped (checkers only find, the
user decides):

- ``code-sample``: the hit sits inside a backtick span or a fenced block,
  or the text after it opens a code statement (a call, an assignment, a
  closing brace). The semicolon is syntax in a quoted example, not prose.

The flag stays narrow on purpose. Prose ends a parenthetical with a closing
paren before a semicolon all the time, so a bracket-shaped neighbour is not
evidence of code. A missed sample only means the agent judges the line, and
that is the safe direction.

``.ini`` files use a leading semicolon as their comment marker, so that
first character is skipped when it opens the comment.

Runs on every non-binary text file. Files whose extension has no comment
syntax in the extractor's table are skipped, so a plain ``README.md`` never
reaches this checker.
"""

import re

import extract_comments

CHECKER_ID = "no-semicolon"
DESCRIPTION = ("semicolons in comment/docstring text (compressed clauses, "
               "rewrite signal)")
PYTHON_ONLY = False

_SEMICOLON = re.compile(";|\uff1b")  # ASCII and fullwidth forms
_BACKTICK_SPAN = re.compile(r"`[^`]*`")
_FENCE = ("```", "~~~")
# What follows a semicolon in quoted code: a call, an assignment, a closer.
_CODE_AFTER = re.compile(
    r"^\s*(?:[A-Za-z_][\w.]*\s*\(|[A-Za-z_][\w.]*\s*=[^=]|[})\]])")


def _in_span(index, spans):
    return any(start <= index < end for start, end in spans)


def _opens_code(line, index):
    return bool(_CODE_AFTER.match(line[index:]))


def run(path, src):
    ext = path[path.rfind("."):].lower() if "." in path else ""
    if ext not in extract_comments.LANG_COMMENT_STYLES:
        return []
    findings = []
    for item in extract_comments.extract_from_source(path, src):
        in_fence = False
        for offset, line in enumerate(item["text"].splitlines() or [""]):
            stripped = line.lstrip()
            if stripped.startswith(_FENCE):
                in_fence = not in_fence
                continue
            hits = list(_SEMICOLON.finditer(line))
            if ext == ".ini" and line.startswith(";"):
                hits = [m for m in hits if m.start() != 0]
            if not hits:
                continue
            spans = [(m.start(), m.end()) for m in _BACKTICK_SPAN.finditer(line)]
            flagged = in_fence or any(
                _in_span(m.start(), spans) or _opens_code(line, m.end())
                for m in hits
            )
            flag_text = "code-sample" if flagged else "none"
            findings.append({
                "file": path,
                "line": item["line"] + offset,
                "column": hits[0].start(),
                "text": stripped,
                "kinds": ["semicolon"],
                "hits": len(hits),
                "flags": ["code-sample"] if flagged else [],
                "message": (
                    f"text carries {len(hits)} semicolon(s) (flags: {flag_text})"
                    " — split into sentences or delete the clause, never keep"
                    " the semicolon"
                ),
            })
    return findings
