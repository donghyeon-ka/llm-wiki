#!/usr/bin/env python3
"""Claude Code hook for LLM Wiki claim traceability.

This hook is intentionally narrow. It does not try to judge whether a claim is
true; it blocks writes that bypass the repository's required evidence structure:

- raw source notes must extract source claims.
- branch notes must map decisions to supporting claims.
- wiki concept notes must keep claim-backed knowledge separate from inference.
- report-like outputs must not claim completion while missing those artifacts.
"""
from __future__ import annotations

import json
import re
import shlex
import sys
from pathlib import Path

ROOT = Path("/home/donghyeon/Documents/LLM Wiki")


def emit_allow(extra: dict | None = None) -> None:
    # Claude Code hooks: allow = exit 0 with no stdout. Structured JSON is only
    # valid for specific hook events such as SubagentStart additionalContext.
    if extra:
        print(json.dumps(extra, ensure_ascii=False))
    sys.exit(0)


def emit_block(reason: str) -> None:
    # Claude Code blocking convention: write reason to stderr and exit 2.
    # Returning Antigravity/Gemini-style JSON from PreToolUse causes
    # "Hook JSON output validation failed — Invalid input".
    print(reason, file=sys.stderr)
    sys.exit(2)


def read_event() -> dict:
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}


def tool_name(event: dict) -> str:
    if isinstance(event.get("tool_name"), str):
        return event["tool_name"]
    tc = event.get("tool_call") or event.get("toolCall") or {}
    if isinstance(tc, dict):
        return tc.get("name") or tc.get("tool_name") or ""
    return ""


def tool_input(event: dict) -> dict:
    if isinstance(event.get("tool_input"), dict):
        return event["tool_input"]
    tc = event.get("tool_call") or event.get("toolCall") or {}
    if not isinstance(tc, dict):
        return {}
    for key in ("input", "arguments", "args"):
        value = tc.get(key)
        if isinstance(value, dict):
            return value
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, dict):
                    return parsed
            except json.JSONDecodeError:
                pass
    return {}


def target_path(inp: dict) -> Path | None:
    for key in ("file_path", "path", "absolute_path", "TargetFile", "target_file"):
        value = inp.get(key)
        if isinstance(value, str) and value:
            p = Path(value)
            return p if p.is_absolute() else ROOT / p
    return None


def write_content(inp: dict) -> str:
    for key in ("content", "CodeContent", "CodeEdit", "text"):
        value = inp.get(key)
        if isinstance(value, str):
            return value
    value = inp.get("new_string") or inp.get("newString")
    return value if isinstance(value, str) else ""


def projected_content(path: Path | None, inp: dict) -> str:
    """Return the file content after a Write/Edit/MultiEdit-style operation.

    Claude Code Edit inputs often contain only old_string/new_string. If we
    inspect the snippet alone, legitimate migrations get blocked because the
    snippet does not include every required section. This function checks the
    projected final file instead whenever enough information is available.
    """
    full = write_content(inp)
    if path is None:
        return full

    # Write-style calls usually provide full content.
    if isinstance(inp.get("content"), str) or isinstance(inp.get("CodeContent"), str):
        return full

    try:
        current = path.read_text(encoding="utf-8") if path.exists() else ""
    except Exception:
        current = ""

    old = inp.get("old_string") or inp.get("oldString")
    new = inp.get("new_string") or inp.get("newString")
    if isinstance(old, str) and isinstance(new, str) and old in current:
        return current.replace(old, new, 1)

    edits = inp.get("edits")
    if isinstance(edits, list):
        projected = current
        for edit in edits:
            if not isinstance(edit, dict):
                continue
            old = edit.get("old_string") or edit.get("oldString")
            new = edit.get("new_string") or edit.get("newString")
            if isinstance(old, str) and isinstance(new, str) and old in projected:
                projected = projected.replace(old, new, 1)
        return projected

    return full or current


def command_string(inp: dict) -> str:
    for key in ("command", "cmd", "CommandLine", "Command", "args"):
        value = inp.get(key)
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            return " ".join(shlex.quote(str(x)) for x in value)
    return ""


def rel_to_root(path: Path | None) -> str:
    if path is None:
        return ""
    try:
        return str(path.resolve().relative_to(ROOT.resolve()))
    except Exception:
        return ""


def has_table(text: str, section: str, columns: list[str]) -> bool:
    if section not in text:
        return False
    start = text.find(section)
    next_section = text.find("\n## ", start + len(section))
    body = text[start: next_section if next_section != -1 else len(text)]
    return all(col in body for col in columns)


def check_markdown_write(rel: str, text: str) -> list[str]:
    failures: list[str] = []
    if not rel.endswith(".md") or not text:
        return failures

    if rel.startswith("raw/official-docs/") or rel.startswith("raw/company-tech-blogs/"):
        if not has_table(
            text,
            "## Claims Extracted",
            ["Claim ID", "Claim", "Evidence quote", "Strength", "Applies to", "Does not prove"],
        ):
            failures.append(
                "raw source note must include `## Claims Extracted` with "
                "`Claim ID | Claim | Evidence quote | Strength | Applies to | Does not prove`."
            )
        if "## Usage Boundaries" not in text:
            failures.append("raw source note must include `## Usage Boundaries`.")

    if rel.startswith("raw/branch-notes/"):
        if not has_table(
            text,
            "## Decision Evidence Map",
            ["Decision ID", "Decision", "Supporting Claims", "Evidence Strength", "Open Risk"],
        ):
            failures.append(
                "branch-note must include `## Decision Evidence Map` mapping each decision to supporting Claim IDs."
            )
        if not re.search(r"^## .*\bClaims To Verify\b", text, re.MULTILINE):
            failures.append("branch-note must include `## Claims To Verify` (bilingual `## 검증해야 할 주장 / Claims To Verify` 도 허용).")
        if re.search(r"(?i)\bofficial(?:ly)? supported\b|공식(?:적으로)?\s*지원", text):
            if not re.search(r"official-(standard|vendor-doc|reference)", text):
                failures.append(
                    "`officially supported` style claim requires an official claim strength "
                    "(`official-standard`, `official-vendor-doc`, or `official-reference`)."
                )

    if rel.startswith("wiki/concepts/"):
        if not has_table(
            text,
            "## Claim-backed Knowledge",
            ["Knowledge Point", "Supporting Claims", "Confidence", "Notes"],
        ):
            failures.append("concept wiki note must include `## Claim-backed Knowledge`.")

    if rel.startswith("docs/superpowers/specs/") and rel.endswith("-report.md"):
        if re.search(r"Verdict:\s*COMPLETE|\*\*Verdict:?\*\*\s*COMPLETE", text):
            required = ["Decision Evidence Map", "Claims Extracted", "UNSUPPORTED_DECISION"]
            missing = [item for item in required if item not in text]
            if missing:
                failures.append(
                    "audit report cannot claim COMPLETE unless it verifies claim traceability. "
                    f"Missing references: {', '.join(missing)}."
                )

    return failures


def command_writes_wiki_docs(command: str) -> bool:
    if not command:
        return False
    doc_path = r"(raw/|wiki/|docs/superpowers/specs/|\.claude/)"
    if not re.search(doc_path, command):
        return False

    # Shell redirection is write only when followed by a non-space target.
    if re.search(r"(?:^|\s)(?:>|>>)\s*[^&\s]", command):
        return True

    write_signal = (
        r"(\btee\b|\bcp\b|\bmv\b|\btouch\b|\btruncate\b|"
        r"\bsed\s+-i\b|\bperl\s+-pi\b|\bcat\s+<<|"
        r"write_text\s*\(|write_bytes\s*\(|\.write\s*\(|fs\.writeFile|"
        r"open\s*\([^)]*,\s*['\"][wax]['\"]|Path\s*\([^)]*\)\.write_)"
    )
    return bool(re.search(write_signal, command))


def subagent_context(event: dict) -> None:
    context = (
        "LLM Wiki claim traceability is mandatory. For raw official-doc/company-tech-blog notes, "
        "extract `## Claims Extracted` rows with Claim IDs and Usage Boundaries. For branch-notes, "
        "write `## Decision Evidence Map` and map every Decision ID to Supporting Claims. "
        "Do not call company tech-blog evidence an official best practice unless corroborated by "
        "official-standard, official-vendor-doc, or official-reference claims. If evidence is absent, "
        "label it UNSUPPORTED_DECISION instead of presenting it as fact."
    )
    # SubagentStart supports context injection via hookSpecificOutput.
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SubagentStart",
            "additionalContext": context,
        }
    }, ensure_ascii=False))
    sys.exit(0)


def subagent_stop_gate(event: dict) -> None:
    message = event.get("last_assistant_message") or ""
    if not isinstance(message, str):
        emit_allow()
    if re.search(r"Verdict:\s*COMPLETE|\bDONE\b|완료", message):
        missing = []
        for term in ("Claim ID", "Decision Evidence Map", "UNSUPPORTED_DECISION"):
            if term not in message:
                missing.append(term)
        if missing and not event.get("stop_hook_active"):
            emit_block(
                "Subagent output claims completion but does not report claim-traceability checks: "
                + ", ".join(missing)
            )
    emit_allow()


def main() -> None:
    event = read_event()
    hook_event = event.get("hook_event_name") or ""

    if hook_event == "SubagentStart":
        subagent_context(event)
    if hook_event == "SubagentStop":
        subagent_stop_gate(event)

    name = tool_name(event)
    inp = tool_input(event)

    if name == "Bash" or "bash" in name.lower() or "command" in name.lower():
        cmd = command_string(inp)
        if command_writes_wiki_docs(cmd):
            emit_block(
                "Direct shell/script writes to wiki docs are blocked. Use Claude Code Write/Edit/MultiEdit "
                "so claim-traceability gates can inspect the target content."
            )
        emit_allow()

    path = target_path(inp)
    rel = rel_to_root(path)

    # Only inspect write-like tools. Read/Skill/Glob/Grep/List must never be
    # blocked just because the existing file is not migrated yet.
    write_like_name = name in {"Write", "Edit", "MultiEdit", "NotebookEdit"} or any(
        token in name.lower() for token in ["write", "edit", "multiedit", "notebookedit"]
    )
    write_like_input = any(k in inp for k in [
        "content", "CodeContent", "CodeEdit", "new_string", "newString", "edits", "text"
    ])
    if not (write_like_name or write_like_input):
        emit_allow()

    text = projected_content(path, inp)
    if not rel:
        emit_allow()

    failures = check_markdown_write(rel, text)
    if failures:
        emit_block("LLM Wiki Claim Gate failed for `" + rel + "`:\n- " + "\n- ".join(failures))
    emit_allow()


if __name__ == "__main__":
    main()
