# Build / validate / sign pipeline — exact commands

The `shortcuts-playground` plugin's PATH wrappers (`resolve-icon`, `validate-shortcut`, `sign-shortcut`) and its PostToolUse auto-validation hook are frequently **absent** — only the skill folder is installed, not the wrapping plugin. So call the Python scripts and the `shortcuts` CLI directly. Paths below assume the skill lives at `~/.claude/skills/shortcuts-playground/` (often a symlink into `~/.agents/skills/…` — either path resolves).

Set once:
```bash
PG=~/.claude/skills/shortcuts-playground
```

## 1. Icon + color

```bash
python3 "$PG/scripts/select_shortcut_icon_color.py" --prompt "what the shortcut does"
# optional explicit overrides:
python3 "$PG/scripts/select_shortcut_icon_color.py" --prompt "…" --icon "robot" --color "purple"
```
Take `icon.glyph_number` → `WFWorkflowIconGlyphNumber`, and `color.value` → `WFWorkflowIconStartColor` from the JSON output.

## 2. Validate (Craig Loop)

```bash
python3 "$PG/scripts/validate_shortcut.py" "Name.xml"
# OS 27 / iOS authoring:
python3 "$PG/scripts/validate_shortcut.py" "Name.xml" --target-macos 27 --target-platform ios
```
`--target-macos`: `26 | 27 | auto` (default) `| latest | all`. `--target-platform`: `macos` (default) `| ios | all`. Env overrides: `SHORTCUTS_PLAYGROUND_TARGET_MACOS`, `SHORTCUTS_PLAYGROUND_TARGET_PLATFORM`.

Loop: validate → read **all** errors → make targeted fixes → re-validate. Stop after ~5 iterations or when the same error repeats twice (the approach is wrong; rethink). Each error names the action index + identifier so you know exactly where to edit.

## 2b. Preflight — cross-action wiring (required, before signing)

```bash
python3 ~/.claude/skills/computron-maker/scripts/preflight_check.py "Name.xml"
```
Exit 0 = clean, 1 = errors. Checks what the validator can't see: dangling `Type=Variable` references (the `CustomOutputName`-is-not-a-variable trap), 1-based key-path violations (`.0.`), unbalanced control-flow groups, menu items vs case titles, unreferenced outputs.

Clear every **ERROR** before signing. **WARN** lines are usually worth a look but don't block.

## 3. Verify an unfamiliar action's schema (optional)

```bash
python3 "$PG/scripts/lookup_action_grounding.py" --identifier <id> --target-macos 27 [--target-platform ios] [--json]
```
Also consult the toolkit snapshots in `$PG/data/*.json` and the working examples in `$PG/golden-shortcuts/` (read `index.jsonl`, then load only the one XML you need).

## 4. Archive the unsigned XML (required)

Keep the raw XML for inspection before signing:
```bash
OUT="$HOME/Documents/Shortcuts Playground"
ARCH="$OUT/$(date +%F)"; mkdir -p "$ARCH" "$OUT"
cp "Name.xml" "$ARCH/Name-$(date +%H%M%S).xml"
```

## 5. Sign

```bash
cp "Name.xml" "$OUT/Name.shortcut"
shortcuts sign --mode anyone --input "$OUT/Name.shortcut" --output "$OUT/Name.shortcut"
```
Modes: `anyone` (default) or `people-who-know-me`. Filename = display name, **no `_signed` suffix**.

If signing fails, see gotcha #8 (clean-copy retry; `plutil -convert binary1` retry).

## 6. Verify (definition of done)

```bash
ls -la "$OUT/Name.shortcut"   # must exist and be non-zero (a signed file is ~19KB+ larger)
```
A signed macOS shortcut begins with the bytes `AEA1`. **Stopping at "validation passed" is a failed build** — an unsigned XML can't be imported.

## 7. Generating the plist (recommended approach)

Build the plist from a short Python script instead of hand-writing XML — it makes UUID wiring and `attachmentsByRange` offset math reliable:

```python
import plistlib, uuid
def new_uuid(): return str(uuid.uuid4()).upper()
# assemble actions = [ {...}, ... ]  (dicts of WFWorkflowActionIdentifier + WFWorkflowActionParameters)
root = {
    "WFWorkflowActions": actions,
    "WFWorkflowClientVersion": "2700.0.4",
    "WFWorkflowIcon": {"WFWorkflowIconGlyphNumber": GLYPH, "WFWorkflowIconStartColor": COLOR},
    "WFWorkflowImportQuestions": [],
    "WFWorkflowInputContentItemClasses": [],   # set non-empty ONLY if the shortcut uses Shortcut Input
    "WFWorkflowMinimumClientVersion": 900,
    "WFWorkflowMinimumClientVersionString": "900",
    "WFWorkflowName": "Name",
    "WFWorkflowOutputContentItemClasses": [],
    "WFWorkflowTypes": [],
}
plistlib.dump(root, open("Name.xml","wb"), fmt=plistlib.FMT_XML)
```
Note `uuid`/`plistlib` here run in your local shell (fine). Do NOT rely on `Date.now()`/`random` inside any Workflow-orchestration script, but a plain generator script like this is unrestricted.
