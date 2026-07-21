#!/usr/bin/env python3
"""Static preflight checks for a Shortcuts plist, run BEFORE signing.

These catch whole-shortcut wiring mistakes that `validate_shortcut.py` does not:
it checks each action's schema, this checks how actions refer to each other.
Every rule here exists because a real shortcut shipped broken and cost a
device round-trip to diagnose.

    python3 preflight_check.py "My Shortcut.xml"

Exit 0 = clean, 1 = findings. Findings are printed as `SEVERITY  action#  message`.
"""
import plistlib
import re
import sys

# Variables the runtime provides; never "created" by an action.
BUILTIN = {"Shortcut Input", "Provided Input", "Clipboard", "Current Date",
           "Device Details", "Ask", "Repeat Item", "Repeat Index"}
BUILTIN_RE = re.compile(r"^Repeat (Item|Index)( \d+)?$")
CREATORS = ("setvariable", "appendvariable")


def load(path):
    with open(path, "rb") as fh:
        return plistlib.load(fh)["WFWorkflowActions"]


def ident(action):
    return action["WFWorkflowActionIdentifier"].rsplit("actions.", 1)[-1]


def walk(node, hit):
    """Depth-first walk over a parameter tree, calling hit(dict) on every dict."""
    if isinstance(node, dict):
        hit(node)
        for value in node.values():
            walk(value, hit)
    elif isinstance(node, list):
        for value in node:
            walk(value, hit)


def check_dangling_variables(actions, findings):
    """A Type=Variable reference to a name no action ever creates reads EMPTY at
    runtime -- silently. The usual cause is confusing CustomOutputName (which
    renames an action's OUTPUT) with a real variable (made by Set Variable)."""
    created, output_names = set(), {}
    for action in actions:
        params = action["WFWorkflowActionParameters"]
        if ident(action) in CREATORS and params.get("WFVariableName"):
            created.add(params["WFVariableName"])
        if params.get("CustomOutputName"):
            output_names[params["CustomOutputName"]] = params.get("UUID")

    for index, action in enumerate(actions):
        refs = []
        walk(action["WFWorkflowActionParameters"],
             lambda d: refs.append(d["VariableName"])
             if d.get("Type") == "Variable" and "VariableName" in d else None)
        for name in refs:
            if name in created or name in BUILTIN or BUILTIN_RE.match(name or ""):
                continue
            if name in output_names:
                findings.append((
                    "ERROR", index,
                    "references Variable %r, but that is a CustomOutputName, not a "
                    "variable. Reference it as ActionOutput with OutputUUID %s, or "
                    "add a Set Variable." % (name, output_names[name])))
            else:
                findings.append((
                    "ERROR", index,
                    "references Variable %r, which no action creates. It will read "
                    "empty at runtime." % name))


def check_key_path_indexes(actions, findings):
    """Shortcuts key paths are 1-BASED. `properties.Title.title.0.plain_text`
    fails with 'you asked for item 0, but the first item is at index 1' -- even
    though the underlying JSON array is 0-indexed."""
    for index, action in enumerate(actions):
        key = action["WFWorkflowActionParameters"].get("WFDictionaryKey")
        if isinstance(key, str) and re.search(r"(^|\.)0(\.|$)", key):
            findings.append((
                "ERROR", index,
                "key path %r uses index 0. Shortcuts key paths are 1-based; "
                "use .1. for the first element." % key))


def check_control_flow_balance(actions, findings):
    """Every control-flow group needs a start (mode 0) and an end (mode 2)."""
    groups = {}
    for index, action in enumerate(actions):
        params = action["WFWorkflowActionParameters"]
        gid = params.get("GroupingIdentifier")
        if gid is None or "WFControlFlowMode" not in params:
            continue
        groups.setdefault(gid, {"modes": [], "first": index, "ident": ident(action)})
        groups[gid]["modes"].append(params["WFControlFlowMode"])
    for gid, info in groups.items():
        if 0 not in info["modes"]:
            findings.append(("ERROR", info["first"],
                             "%s group has no start (mode 0)" % info["ident"]))
        if 2 not in info["modes"]:
            findings.append(("ERROR", info["first"],
                             "%s group is never closed (no mode 2)" % info["ident"]))


def check_menu_cases(actions, findings):
    """Each Choose from Menu item needs exactly one matching case action, with
    titles matching exactly and in the same order."""
    menus = {}
    for index, action in enumerate(actions):
        if ident(action) != "choosefrommenu":
            continue
        params = action["WFWorkflowActionParameters"]
        gid = params.get("GroupingIdentifier")
        entry = menus.setdefault(gid, {"items": None, "cases": [], "first": index})
        if params.get("WFControlFlowMode") == 0:
            entry["items"] = params.get("WFMenuItems") or []
        elif params.get("WFControlFlowMode") == 1:
            entry["cases"].append(params.get("WFMenuItemTitle"))
    for gid, entry in menus.items():
        if entry["items"] is None:
            continue
        if entry["items"] != entry["cases"]:
            findings.append((
                "ERROR", entry["first"],
                "menu items %r do not match case titles %r (must match exactly, "
                "same order, one case each)" % (entry["items"], entry["cases"])))


def check_unreferenced_outputs(actions, findings):
    """A Text/Number/URL/Count output nobody consumes is usually a wiring slip
    (and the bundled validator rejects several of these outright)."""
    watched = {"gettext", "number", "url", "count", "format.date", "math"}
    referenced = set()
    for action in actions:
        walk(action["WFWorkflowActionParameters"],
             lambda d: referenced.add(d["OutputUUID"])
             if d.get("Type") == "ActionOutput" and "OutputUUID" in d else None)
    for index, action in enumerate(actions):
        params = action["WFWorkflowActionParameters"]
        uuid = params.get("UUID")
        if ident(action) in watched and uuid and uuid not in referenced:
            findings.append(("WARN", index,
                             "%s output is never referenced" % ident(action)))


CHECKS = (check_dangling_variables, check_key_path_indexes,
          check_control_flow_balance, check_menu_cases,
          check_unreferenced_outputs)


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    actions = load(argv[1])
    findings = []
    for check in CHECKS:
        check(actions, findings)

    errors = [f for f in findings if f[0] == "ERROR"]
    for severity, index, message in sorted(findings, key=lambda f: (f[0], f[1])):
        print("%-5s action %-4s %s" % (severity, index, message))
    print("\n%d action(s) checked -- %d error(s), %d warning(s)"
          % (len(actions), len(errors), len(findings) - len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
