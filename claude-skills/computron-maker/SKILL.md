---
name: computron-maker
description: Interactively build, edit, and debug macOS and iOS Apple Shortcuts from a plain-language description of what to automate. Asks clarifying questions first, then assembles the shortcut plist, validates, signs, and verifies the signed file. Use whenever the user wants to create a shortcut, make a .shortcut file, automate something on their Mac or iPhone, set up a Shortcuts automation (folder, time, screenshot, NFC, share sheet, alarm, focus, etc.), edit or remix an existing shortcut, or fix a shortcut that is failing or misbehaving — even when they only say "I want to automate X", "can you make me a shortcut that…", or describe a repetitive task without naming Shortcuts at all. Reuses the shortcuts-playground skill for action schemas, validation, and signing, and carries hard-won debugging lessons so common Shortcuts failures are avoided up front.
---

# Computron Maker

Build, edit, and debug Apple Shortcuts through a guided conversation: the user describes what they want to automate, you ask the few questions that actually change the build, then you assemble → validate → sign → verify a real `.shortcut` file.

This skill is an **orchestrator**. It does not re-document the ~2,700 Shortcuts actions — the `shortcuts-playground` skill already does that authoritatively, and this skill leans on it for action identifiers, parameter schemas, the validator, and the icon resolver. What this skill adds is (1) the interactive intake flow, and (2) a set of verified debugging lessons that otherwise take many painful rounds to rediscover. Read [references/gotchas.md](references/gotchas.md) before writing any Run Shell Script, Set Variable, file-move, or Finder-tag logic — those are exactly the actions that fail in non-obvious ways.

## How it works (the loop)

1. **Intake** — restate the automation in one line, then ask the clarifying questions that change the build. Don't assume the trigger, input, or output.
2. **Build** — assemble the plist actions, resolve an icon, write the `.xml`.
3. **Validate** — run the Craig Loop (validate → fix → re-validate) until clean.
4. **Sign & verify** — archive the unsigned XML, sign to a `.shortcut`, confirm the signed file exists with non-zero size.
5. **Debug** (when a real run fails) — reproduce, instrument, test logic locally, read the *actual* error, fix, re-sign.

The exact commands for build/validate/sign live in [references/pipeline.md](references/pipeline.md) (the plugin wrapper commands `resolve-icon` / `validate-shortcut` / `sign-shortcut` are often NOT on PATH, so call the Python scripts and `shortcuts sign` directly).

## Step 1 — Intake (the part that matters most)

Most bad shortcuts come from building before understanding the trigger and the data flow. Slow down here.

1. **Restate** the goal in one sentence and reflect it back: "So you want a shortcut that, when X happens, does Y to Z." This catches misunderstandings for free.
2. **Ask the clarifying questions** that would change what you build — batched into the host's question UI when available, not one at a time. Use [references/clarifying-questions.md](references/clarifying-questions.md) to pick the right questions for the automation category. The always-relevant four:
   - **Trigger**: manual run, share sheet, or a Personal Automation (folder change, time of day, screenshot taken, NFC, arriving/leaving, focus, alarm…)? This determines the whole shape, including whether there's an input at all.
   - **Input**: what does the shortcut receive? For automations, be careful — *the input is often not what it seems* (see the ExtensionInput gotcha).
   - **Output / effect**: what's the end result — a file saved, a message sent, a notification, a moved+tagged file?
   - **Platform**: macOS or iOS? This gates which actions are even available (Run Shell Script, Finder tags, and most filesystem tricks are macOS-only).
3. **Confirm a short action plan** (3–6 bullets of the steps the shortcut will take) before building. Cheap to adjust in words, expensive to adjust in plist.

Don't over-interrogate. If a detail has an obvious default (icon color, a file extension), pick it and mention it rather than asking.

## Step 2 — Build

Follow the shortcuts-playground pipeline, condensed:

1. **Generate UUIDs** up front with `uuidgen` — uppercase, one per action that produces output or is referenced. Never use repeating-hex placeholders (e.g. `AAAA…`); the validator rejects them.
2. **Resolve an icon/color** with the icon resolver (see pipeline.md) and set `WFWorkflowIconGlyphNumber` + `WFWorkflowIconStartColor`.
3. **Assemble the actions.** Verify every action identifier and parameter against the playground references before using it — *never invent identifiers*:
   - Action IDs & params: `shortcuts-playground/ACTIONS.md`, `APPINTENTS.md`, `THIRD_PARTY_ACTIONS.md`
   - Variables / attachments: `shortcuts-playground/VARIABLES.md`
   - Loops, If, menus: `shortcuts-playground/CONTROL_FLOW.md`
   - Find/Filter predicates: `shortcuts-playground/FILTERS.md`
   - Working end-to-end patterns: `shortcuts-playground/golden-shortcuts/index.jsonl` (read the index, then load only the one XML you need)
   - When an identifier is allowlisted but its parameter schema is undocumented anywhere: **stop and ask the user** rather than reverse-engineering local databases.
   - Prefer generating the plist from a small Python script (build a dict, `plistlib.dump(..., fmt=FMT_XML)`) rather than hand-writing XML — it makes UUID wiring and `attachmentsByRange` offsets far less error-prone. This is how the reference shortcuts in this skill's lineage were built.
4. **Start every shortcut with two Comment actions** — this is the attribution block, and it **overrides** the shortcuts-playground BEST_PRACTICES second-comment text (do not emit "Shortcuts generated by Shortcuts Playground"):
   1. **First Comment:** a detailed description of what the shortcut does.
   2. **Second Comment:** attribution + the original prompt, in this exact format:
      ```
      Generated by the computron-maker skill. May contain mistakes. Always check the shortcut's actions first.

      This shortcut was created via the following user prompt:

      > {User Prompt}
      ```
   The validator requires the disclaimer line (`May contain mistakes. Always check the shortcut's actions first.`) and the prompt block in this second Comment.
5. **Add repair-oriented Comments** before each major block, in Shortcuts UI wording (no `WF*` jargon, no UUIDs), describing what must be wired — the validator requires a minimum comment density and a comment before each control-flow start.
6. **Write** the plist to `Name.xml`.

## Step 3 — Validate (Craig Loop) + preflight

Two checks, both required. They catch different things:

1. **`validate_shortcut.py`** (from shortcuts-playground) — per-action schema: identifiers, parameter shapes, comment density, control-flow modes.
2. **`scripts/preflight_check.py`** (this skill) — *cross-action wiring*, which the validator does not see: variables referenced but never created (including `CustomOutputName` mistaken for a variable), 1-based key-path violations, unclosed control-flow groups, menu items without matching cases, orphaned outputs.

Run the validator, read **all** the errors, make targeted fixes, re-validate. Max ~5 iterations; if the same error persists across two passes, the approach is wrong — stop and rethink, don't chat the validator. Then run the preflight and clear every ERROR before signing. Commands in [references/pipeline.md](references/pipeline.md).

**A shortcut that passes the validator can still be broken.** Both bugs in a recently shipped shortcut — a variable that never resolved and a 0-indexed key path — passed validation cleanly and failed on device. The preflight catches both statically. Never treat "validation passed" as "it works."

## Step 4 — Sign & verify

Archive the unsigned XML into the dated output folder, then sign in place to a `.shortcut` whose filename equals the display name (no `_signed` suffix). **Definition of done: the signed `.shortcut` exists with non-zero size.** "Validation passed" alone is a failed build — a validated XML that was never signed can't be imported. Commands in [references/pipeline.md](references/pipeline.md).

Then tell the user where the file is and how to use it (double-click to import on macOS; for automations, they wire it in via a Run Shortcut action, since existing signed automations can't be edited by tooling — see the AEA gotcha).

## Step 5 — Debug a failing real run

When the user reports the shortcut errored or misbehaved, resist guessing. Work it like a bug:

1. **Get the real error.** Ask them to tap "Show" on the failure and send the final exception line (or a screenshot). A traceback line number tells you exactly which step failed.
2. **Instrument.** Temporarily insert a **Notification** action right before the failing step showing the resolved values (variable contents, a file path). Empty/None values are the whole diagnosis most of the time. Remove it once fixed.
3. **Test logic locally when possible.** If a Run Shell Script (python/bash) is the suspect, reconstruct the script with sample values and run it against a throwaway file on disk *before* re-signing — verify the move/tag/write actually happens. This is how you catch silent failures the shortcut runtime hides.
4. **Cross-check against [references/gotchas.md](references/gotchas.md).** Most Shortcuts failures are one of a small set of known traps (empty Set Variable, file-object-vs-path, input-is-the-folder, silent tag writes). Check there first.
5. **Fix, re-validate, re-sign, re-verify.** Every edit after validation needs another validate + sign pass.

## Platform note (macOS vs iOS)

Guidance here is macOS-primary because that's where the filesystem power (and the sharp edges) live. Before building an iOS shortcut, flag what won't port: **Run Shell Script, Finder tags (`xattr`), and arbitrary filesystem paths are macOS-only.** On iOS, lean on native actions (Save File, Get Contents of Folder, Set Name, Photos actions) and app AppIntents instead. If the user wants the same automation on both, expect two different builds.

## Reuse & inspiration

- **Engine:** the `shortcuts-playground` skill (reference docs, `scripts/validate_shortcut.py`, `scripts/select_shortcut_icon_color.py`, `data/*.json` toolkit snapshots, `golden-shortcuts/`). Treat `shortcuts-generator` as a legacy subset — prefer playground.
- **Example catalog (inspiration only):** the community "iOS Shortcuts Catalog" gist (`gist.github.com/brucebentley/19d744dc7371309a9ec8028a880a2692`) — 18 categories of ready-made shortcuts via iCloud links. Useful for showing the user what's possible; it is not technical API documentation.
