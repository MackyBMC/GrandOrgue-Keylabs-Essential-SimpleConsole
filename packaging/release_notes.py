"""Release reasons: one entry per release in release-reason.yaml (newest first).

The release task writes the entry from what you type (add_entry); the release workflow turns the entry for the pushed tag into the GitHub
release text (render). No entry for a tag means the release text says so; the build still goes ahead.

    python packaging/release_notes.py add 2.1.1-14 fix "One-line reason" "optional detail" "optional detail"
    python packaging/release_notes.py render v2.1.1-14

CHANGELOG
2026-12-18  New (v2.1.1-15).
"""
import datetime
import json
import os
import sys
from typing import Any, Dict, List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE = os.path.join(ROOT, "release-reason.yaml")
KINDS = ("fix", "feature", "docs", "build")
HEADER = (
    "# Why each release was built, newest first. Written by the release task from what you type; the release workflow\n"
    "# turns the entry for the pushed tag into the GitHub release text. kind: fix | feature | docs | build.\n\n"
)
PLATFORM_NOTE = (
    "**Platform status:** Windows is supported; the Linux package is experimental and requires validation on real hardware. "
    "macOS is deferred. See the assets for the platforms included in this release.\n"
    "Settings live in your user folder and survive upgrades. Verify downloads with `SHA256SUMS.txt`."
)


def _version(text: str) -> str:
    text = text.strip()
    return text[1:] if text[:1] in ("v", "V") else text


def load(path: str = FILE) -> List[Dict[str, Any]]:
    import yaml
    try:
        with open(path, encoding="utf-8") as handle:
            data = yaml.safe_load(handle)
    except OSError:
        return []
    return [entry for entry in data if isinstance(entry, dict)] if isinstance(data, list) else []


def _quote(value: Any) -> str:
    return json.dumps(str(value), ensure_ascii=False)          # a double-quoted JSON string is a valid YAML scalar


def save(entries: List[Dict[str, Any]], path: str = FILE) -> None:
    lines: List[str] = []
    for entry in entries:
        lines.append(f"- version: {_quote(entry['version'])}")
        lines.append(f"  date: {_quote(entry.get('date', ''))}")
        lines.append(f"  kind: {entry.get('kind', 'fix')}")
        lines.append(f"  summary: {_quote(entry.get('summary', ''))}")
        details = [str(item) for item in (entry.get("details") or []) if str(item).strip()]
        if details:
            lines.append("  details:")
            lines.extend(f"    - {_quote(item)}" for item in details)
        lines.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(HEADER + "\n".join(lines))


def add_entry(version: str, kind: str, summary: str, details: Optional[List[str]] = None,
              date: Optional[str] = None, path: str = FILE) -> Dict[str, Any]:
    """Write (or replace) the entry for a version; newest first."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    if not summary.strip():
        raise ValueError("a release needs a one-line reason")
    version = _version(version)
    entry: Dict[str, Any] = {"version": version, "date": date or datetime.date.today().isoformat(), "kind": kind,
                             "summary": summary.strip(), "details": [d.strip() for d in (details or []) if d.strip()]}
    entries = [e for e in load(path) if _version(str(e.get("version", ""))) != version]
    save([entry] + entries, path)
    return entry


def render(tag: str, path: str = FILE) -> str:
    """Markdown release text for a tag: its reason, then the platform note."""
    version = _version(tag)
    for entry in load(path):
        if _version(str(entry.get("version", ""))) == version:
            body = [f"## {version}: {entry.get('kind', 'fix')}", "", str(entry.get("summary", ""))]
            details = entry.get("details") or []
            if details:
                body.append("")
                body.extend(f"- {item}" for item in details)
            return "\n".join(body) + "\n\n" + PLATFORM_NOTE + "\n"
    print(f"warning: no entry for {version} in release-reason.yaml", file=sys.stderr)
    return PLATFORM_NOTE + "\n"


def main(argv: List[str]) -> int:
    if len(argv) >= 2 and argv[0] == "render":
        sys.stdout.write(render(argv[1]))
        return 0
    if len(argv) >= 4 and argv[0] == "add":
        add_entry(argv[1], argv[2], argv[3], argv[4:])
        print(f"release-reason.yaml: entry for {_version(argv[1])} written")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
