#!/usr/bin/env python3
"""Fail if any text file contains invisible or bidirectional Unicode characters.

These characters can hide instructions in agent rules files (the "Rules File
Backdoor" attack) or make code read differently to humans and compilers
("Trojan Source"). Usage: python3 -I .security/scripts/check_unicode.py [path ...]
Exit code 1 if anything is found.

Agent instruction files (CLAUDE.md, AGENTS.md, Copilot instructions and prompts,
skills, rules files, MCP config, .security/) are always scanned strictly: no size
limit, no emoji exception, and a file that is not valid UTF-8 is itself a finding.
Elsewhere, an emoji's variation selector (U+FE0F) or joiner (U+200D) next to an
emoji is allowed. Other exceptions go in docs/security/unicode-allowlist.txt, one
"path:U+XXXX" per line, reviewed under CODEOWNERS.
"""
import os
import sys

SUSPICIOUS = {
    0x200B: "ZERO WIDTH SPACE",
    0x200C: "ZERO WIDTH NON-JOINER",
    0x200D: "ZERO WIDTH JOINER",
    0x200E: "LEFT-TO-RIGHT MARK",
    0x200F: "RIGHT-TO-LEFT MARK",
    0x202A: "LEFT-TO-RIGHT EMBEDDING",
    0x202B: "RIGHT-TO-LEFT EMBEDDING",
    0x202C: "POP DIRECTIONAL FORMATTING",
    0x202D: "LEFT-TO-RIGHT OVERRIDE",
    0x202E: "RIGHT-TO-LEFT OVERRIDE",
    0x2060: "WORD JOINER",
    0x2061: "FUNCTION APPLICATION",
    0x2062: "INVISIBLE TIMES",
    0x2063: "INVISIBLE SEPARATOR",
    0x2064: "INVISIBLE PLUS",
    0x2066: "LEFT-TO-RIGHT ISOLATE",
    0x2067: "RIGHT-TO-LEFT ISOLATE",
    0x2068: "FIRST STRONG ISOLATE",
    0x2069: "POP DIRECTIONAL ISOLATE",
    0xFEFF: "ZERO WIDTH NO-BREAK SPACE (BOM)",
    0x00AD: "SOFT HYPHEN",
}
# Unicode "tag" characters (U+E0000 to U+E007F) can encode hidden ASCII text.
TAG_RANGE = range(0xE0000, 0xE0080)
# Variation selectors can also smuggle data.
VS_RANGES = (range(0xFE00, 0xFE10), range(0xE0100, 0xE01F0))

INSTRUCTION_NAMES = {"CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "AGENTS.override.md", "GEMINI.md",
                     "copilot-instructions.md", ".cursorrules", ".windsurfrules", ".mcp.json"}
INSTRUCTION_PARTS = (".security/", ".claude/", ".codex/", ".cursor/", ".github/instructions/",
                     ".github/prompts/", ".github/agents/", ".github/chatmodes/", ".windsurf/")
ALLOWLIST_FILE = os.path.join("docs", "security", "unicode-allowlist.txt")

SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", ".venv", "venv", "__pycache__", ".next", "target", "bin", "obj"}
MAX_BYTES = 2_000_000


def describe(cp):
    if cp in SUSPICIOUS:
        return SUSPICIOUS[cp]
    if cp in TAG_RANGE:
        return "TAG CHARACTER"
    for r in VS_RANGES:
        if cp in r:
            return "VARIATION SELECTOR"
    return None


def is_instruction_file(path):
    norm = path.replace(os.sep, "/")
    if os.path.basename(norm) in INSTRUCTION_NAMES:
        return True
    if norm.endswith((".instructions.md", ".prompt.md", ".agent.md", ".chatmode.md", ".mdc")):
        return True
    return any(part in norm + "/" or norm.startswith(part) for part in INSTRUCTION_PARTS)


def is_emoji(ch):
    cp = ord(ch)
    return cp >= 0x1F000 or 0x2600 <= cp <= 0x27BF or 0x2190 <= cp <= 0x21FF or 0x2300 <= cp <= 0x23FF or cp in (0x00A9, 0x00AE, 0x203C, 0x2049, 0x2122, 0x2139, 0x3030, 0x303D)


def scan_file(path, allowed=frozenset()):
    findings = []
    strict = is_instruction_file(path)
    try:
        if os.path.getsize(path) > MAX_BYTES and not strict:
            return findings
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return findings
    if b"\x00" in raw[:8192] and not strict:
        return findings  # binary
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        if strict:
            findings.append((0, 0, "agent instruction file is not valid UTF-8 (cannot be checked; convert it)"))
        return findings
    for lineno, line in enumerate(text.splitlines(), 1):
        for col, ch in enumerate(line, 1):
            cp = ord(ch)
            if lineno == 1 and col == 1 and cp == 0xFEFF:
                continue  # a leading BOM is common and harmless
            name = describe(cp)
            if not name:
                continue
            if not strict and cp in (0xFE0F, 0x200D):
                prev = line[col - 2] if col >= 2 else ""
                nxt = line[col] if col < len(line) else ""
                if (prev and is_emoji(prev)) or (nxt and is_emoji(nxt)):
                    continue
            if f"U+{cp:04X}" in allowed:
                continue
            findings.append((lineno, col, f"U+{cp:04X} {name}" + (" [agent instruction file]" if strict else "")))
    return findings


def load_allowlist(roots):
    allow = {}
    for root in roots:
        base = root if os.path.isdir(root) else "."
        path = os.path.join(base, ALLOWLIST_FILE)
        try:
            with open(path, encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line or line.startswith("#") or ":U+" not in line:
                        continue
                    rel, cp = line.rsplit(":", 1)
                    allow.setdefault(os.path.normpath(os.path.join(base, rel)), set()).add(cp.upper())
        except OSError:
            pass
    return allow


def walk(paths):
    for root_path in paths:
        if os.path.isfile(root_path):
            yield root_path
            continue
        for root, dirs, files in os.walk(root_path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS or d == ".security"]
            for name in files:
                yield os.path.join(root, name)


def main():
    paths = sys.argv[1:] or ["."]
    bad = 0
    allow = load_allowlist(paths)
    for path in walk(paths):
        allowed = frozenset(allow.get(os.path.normpath(path), ()))
        if is_instruction_file(path):
            allowed = frozenset()  # no exceptions for instruction files
        for lineno, col, what in scan_file(path, allowed):
            print(f"{path}:{lineno}:{col}: {what}")
            bad += 1
    if bad:
        print(f"\n{bad} hidden or bidirectional Unicode character(s) found. Review these lines before merging.")
        return 1
    print("No hidden Unicode characters found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
