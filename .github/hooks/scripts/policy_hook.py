#!/usr/bin/env python3
import json
import re
import sys
from typing import Any


def deep_find(value: Any, target_keys: set[str], found: list[Any]) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if key in target_keys:
                found.append(item)
            deep_find(item, target_keys, found)
    elif isinstance(value, list):
        for item in value:
            deep_find(item, target_keys, found)


def json_out(payload: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(payload))


# Tools that write or modify files. Cline's file-writing tool is `editor`;
# the older function-style names are kept for portability.
EDIT_TOOLS = {
    "functions.apply_patch",
    "functions.create_file",
    "editor",
    "apply_patch",
    "edit",
    "create",
    "str_replace_editor",
    "write_to_file",
    "replace_in_file",
}


raw = sys.stdin.read()

try:
    data = json.loads(raw) if raw.strip() else {}
except json.JSONDecodeError:
    data = {}

if not isinstance(data, dict):
    data = {}


def normalize(value: Any) -> Any:
    # The extension payload JSON-stringifies nested values (e.g. parameters);
    # parse those back so deep_find can see through them.
    if isinstance(value, str):
        stripped = value.strip()
        if stripped.startswith("{") or stripped.startswith("["):
            try:
                return normalize(json.loads(stripped))
            except json.JSONDecodeError:
                return value
        return value
    if isinstance(value, dict):
        return {key: normalize(item) for key, item in value.items()}
    if isinstance(value, list):
        return [normalize(item) for item in value]
    return value


data = normalize(data)

event_candidates: list[Any] = []
deep_find(data, {"hookEventName", "eventName"}, event_candidates)
# Prefer the event name passed by the hook wrappers as argv[1] (the Cline
# extension payload does not carry a top-level event field); fall back to
# whatever the payload carries for other surfaces.
event_name = sys.argv[1] if len(sys.argv) > 1 else ""
if not event_name:
    event_name = next((str(item) for item in event_candidates if item), "")
event_name = event_name.strip().lower()

tool_candidates: list[Any] = []
deep_find(data, {"toolName", "tool_name", "recipient_name"}, tool_candidates)
tool_name = next((str(item) for item in tool_candidates if item), "")

command_candidates: list[Any] = []
deep_find(data, {"command", "commands"}, command_candidates)
commands: list[str] = []
for item in command_candidates:
    if isinstance(item, str):
        commands.append(item)
    elif isinstance(item, list):
        for entry in item:
            if isinstance(entry, str):
                commands.append(entry)
            elif isinstance(entry, dict) and entry.get("command"):
                commands.append(str(entry["command"]))
combined_commands = "\n".join(commands)

path_candidates: list[Any] = []
deep_find(data, {"filePath", "path", "filePaths"}, path_candidates)
paths_text = raw + "\n" + "\n".join(str(item) for item in path_candidates)


def pretool_response(reason: str) -> None:
    json_out(
        {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": reason,
            }
        }
    )


if event_name == "pretooluse":
    kubectl_mutation = re.search(
        r"(^|\s)kubectl\s+(apply|delete|replace|patch)($|\s)",
        combined_commands,
        re.IGNORECASE,
    )
    argocd_mutation = re.search(
        r"(^|\s)argocd\s+app\s+(create|delete|set|sync)($|\s)",
        combined_commands,
        re.IGNORECASE,
    )

    if kubectl_mutation:
        pretool_response(
            "Cluster-mutating kubectl commands should not run by default. Only proceed if the target cluster is clear and the user explicitly asked for execution."
        )
        sys.exit(0)

    if argocd_mutation:
        pretool_response(
            "ArgoCD app mutations affect deployment state. Confirm the target app and intent before proceeding."
        )
        sys.exit(0)

    git_history_mutation = re.search(
        r"(^|[\s;&|])git\s+(?:"
        r"commit|push|pull|merge|rebase|revert|cherry-pick|am|filter-branch|filter-repo"
        r"|reset\s+\S"
        r"|tag\s+(?!-l\b|--list\b|-n\b|--contains\b)\S"
        r")",
        combined_commands,
        re.IGNORECASE,
    )

    if git_history_mutation:
        pretool_response(
            "Git history mutations are blocked by the repository never-commit policy. Agents must not run git commit, push, pull, merge, rebase, revert, cherry-pick, am, filter-branch/filter-repo, reset (with arguments), or tag creation/deletion. Read-only inspection (git log, git status, git diff, git show, git branch, git tag -l, git fetch, git reflog, bare git reset) is allowed. The user performs all history operations manually from their own terminal."
        )
        sys.exit(0)

if event_name == "posttooluse":
    code_touched = tool_name in EDIT_TOOLS and re.search(
        r"src/.*\.py|test/.*\.py", paths_text, re.IGNORECASE
    )
    infra_touched = tool_name in EDIT_TOOLS and re.search(
        r"\.iac/.*\.(yml|yaml)", paths_text, re.IGNORECASE
    )
    workflow_touched = tool_name in EDIT_TOOLS and re.search(
        r"\.github/workflows/.*\.(yml|yaml)", paths_text, re.IGNORECASE
    )

    messages: list[str] = []
    if code_touched:
        messages.append(
            "Code files changed. Before finishing, run both `make standards` and `make test`; they are the repo's required quality gates."
        )
    if infra_touched:
        messages.append(
            "Infrastructure manifests changed. Before finishing, review `.iac/k8s-loc/`, `.iac/k8s-cloudsync/`, and `.iac/argocd/` for environment alignment and referenced resource drift."
        )
    if workflow_touched:
        messages.append(
            "Workflow files changed. Before finishing, confirm the workflow still matches the repo's packaging, Docker, and `.iac/` runtime assumptions."
        )

    if messages:
        json_out({"systemMessage": "\n".join(messages)})
        sys.exit(0)

json_out({})
