"""Small heuristic guard for common credentials in tracked files (not a security audit)."""

import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "Telegram bot token": re.compile(r"\b\d{6,12}:[A-Za-z0-9_-]{30,}\b"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}


def scan(text: str) -> list[tuple[int, str]]:
    return [
        (number, kind)
        for number, line in enumerate(text.splitlines(), 1)
        for kind, pattern in PATTERNS.items()
        if pattern.search(line)
    ]


def main() -> int:
    files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    findings = 0
    for name in filter(None, files):
        path = Path(name)
        if not path.is_file():
            continue
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            print(f"{name}: tracked environment file must be removed")
            findings += 1
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeError:
            continue
        for line, kind in scan(text):
            # Never print matching text or values, even on failure.
            print(f"{name}:{line}: possible {kind}")
            findings += 1
    print(f"Credential guard: {findings} finding(s) in tracked files.")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
