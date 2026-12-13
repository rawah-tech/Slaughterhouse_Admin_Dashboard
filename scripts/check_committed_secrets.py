#!/usr/bin/env python3
"""Reject committed credentials and local secret files.

Scans the current Git index; does not claim to remove credentials from history.
Never prints matching secret values.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

TOKEN_PATTERNS = {
    "Google API key": re.compile(r"AIza[A-Za-z0-9_-]{30,}"),
    "GitHub access token": re.compile(r"gh(?:p|o|u|s|r)_[A-Za-z0-9_]{35,}"),
    "AWS access key ID": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}

# Old path once contained a committed key; use src/config/env.js instead.
LEGACY_CONFIG_PATH = "src/client-config.js"
PRIVATE_SUFFIXES = {".pem", ".p12", ".pfx", ".key", ".jks", ".keystore"}


def is_forbidden_path(file_name: str) -> bool:
    path = Path(file_name)
    basename = path.name
    return (
        file_name == LEGACY_CONFIG_PATH
        or basename == ".env"
        or (basename.startswith(".env.") and basename != ".env.example")
        or path.suffix.lower() in PRIVATE_SUFFIXES
    )


def token_types(content: str) -> list[str]:
    return [
        name for name, expression in TOKEN_PATTERNS.items()
        if expression.search(content)
    ]


def scan_tracked_files() -> list[tuple[str, str]]:
    files = subprocess.check_output(["git", "ls-files", "-z"]).decode("utf-8").split("\0")
    findings: list[tuple[str, str]] = []
    for filename in files:
        if not filename:
            continue
        if is_forbidden_path(filename):
            findings.append((filename, "prohibited tracked local credential file"))
            continue
        path = Path(filename)
        if not path.is_file():
            continue
        data = path.read_bytes()
        if b"\0" in data:
            continue  # Binary files are checked by filename, not text patterns.
        try:
            content = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for kind in token_types(content):
            findings.append((filename, kind))
    return findings


def self_test() -> None:
    synthetic_key = "AIza" + ("A" * 35)
    assert "Google API key" in token_types("const key = '" + synthetic_key + "';")
    assert not token_types("does not contain tokens")
    assert not token_types("VITE_GOOGLE_MAPS_API_KEY=replace_with_a_restricted_browser_key")
    assert is_forbidden_path(".env.local")
    assert is_forbidden_path("config/.env")
    assert is_forbidden_path(LEGACY_CONFIG_PATH)
    assert not is_forbidden_path(".env.example")
    print("PASS: secret guard self-tests")


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        self_test()
        return 0
    findings = scan_tracked_files()
    for filename, kind in findings:
        # Do not include matched text or values in CI logs.
        print(f"ERROR: {filename}: {kind}", file=sys.stderr)
    if findings:
        print(f"FAIL: {len(findings)} committed secret pattern(s) or forbidden file(s).", file=sys.stderr)
        return 1
    print("PASS: no recognized committed credential patterns or local credential files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
