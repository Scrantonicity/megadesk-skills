# Shortcuts gotchas — verified failures and fixes

Non-obvious ways macOS/iOS Shortcuts break, each learned by watching a real shortcut fail and fixing it. Format: **symptom → cause → fix**. Read the relevant section *before* writing that kind of action — every one of these cost multiple debugging rounds to find.

Entries marked **[static]** are caught automatically by `scripts/preflight_check.py`. Run it before signing; it checks cross-action wiring that `validate_shortcut.py` does not.

## Sections
1. [Variables & wiring](#1-variables--wiring)
2. [HTTP requests & JSON APIs](#2-http-requests--json-apis)
3. [Lists, dictionaries & selection](#3-lists-dictionaries--selection)
4. [Control flow & loops](#4-control-flow--loops)
5. [Shell scripts & files (macOS)](#5-shell-scripts--files-macos)
6. [Runtime & third-party app behaviour](#6-runtime--third-party-app-behaviour)
7. [Signing & distribution](#7-signing--distribution)
8. [Debugging tactics that work](#8-debugging-tactics-that-work)

---

## 1. Variables & wiring

### 1.1 Set Variable silently drops literal strings
**Symptom:** A `Set Variable` fed a constant imports fine, but at runtime the variable is **empty**.

**Cause:** `is.workflow.actions.setvariable` with a bare literal `WFTextTokenString` (a string with no `attachmentsByRange`) does not reliably store the value.

**Fix:** Emit a **Text** action (`is.workflow.actions.gettext`) holding the constant, then wire *its* output into `WFInput` as a `WFTextTokenAttachment`.

```python
def leaf_set_constant(var_name, value):
    uid = new_uuid()
    return [
        act("is.workflow.actions.gettext", {"UUID": uid, "WFTextActionText": value}),
        act("is.workflow.actions.setvariable", {
            "WFVariableName": var_name,
            "WFInput": {"Value": {"OutputUUID": uid, "OutputName": "Text",
                                   "Type": "ActionOutput"},
                        "WFSerializationType": "WFTextTokenAttachment"},
        }),
    ]
```

### 1.2 `CustomOutputName` is NOT a variable **[static]**
**Symptom:** A value reads empty at runtime with no error. Downstream a URL comes out malformed (e.g. Notion `invalid_request_url` from `/v1/blocks//children`), or a comparison never matches.

**Cause:** `CustomOutputName` renames an action's **output** — reachable only as `{Type: ActionOutput, OutputUUID: <that action's UUID>}`. It does **not** create a named variable. Referencing it as `{Type: Variable, VariableName: "..."}` silently resolves to nothing.

**Fix:** Either reference it as an `ActionOutput` with the producing action's UUID, or add a real `Set Variable`. A `Type=Variable` reference is only valid for names created by **Set Variable / Add to Variable**, or runtime built-ins (`Repeat Item`, `Repeat Index`, `Shortcut Input`, …).

> Shipped in a book-logging shortcut: a Choose from List labelled `ChosenTitle` via `CustomOutputName` was compared as a variable, so the title never matched, the page-id variable stayed empty, and the request URL collapsed. Two lines, one wasted device round-trip.

### 1.3 Display parameters need `WFTextTokenString`, data flow takes `WFTextTokenAttachment`
- **Display** (`WFAlertActionMessage/Title`, `WFNotificationActionBody/Title`, `Text` on Show Result, `WFTextActionText`) MUST use `WFTextTokenString` — `string` of `￼` plus `attachmentsByRange` — **even for a single variable**. `WFTextTokenAttachment` there renders default/empty text at runtime.
- **Data flow** (`WFInput`, `WFVariable`, `WFDate`) takes `WFTextTokenAttachment`.

### 1.4 Passing a dictionary or typed value into an action
Use `WFTextTokenAttachment` (`{Value: <outputref>, WFSerializationType: WFTextTokenAttachment}`), NOT a `￼` `WFTextTokenString` token — the text token coerces the dict to a string, so e.g. `getvalueforkey` returns empty. This silently sent a successful API call down an error branch.

### 1.5 `attachmentsByRange` offsets are UTF-16 code units
A non-BMP emoji (📖, 🧾) counts as **2**. Compute with `len(prefix.encode("utf-16-le")) // 2`, not `len(prefix)`. BMP characters (Hebrew, ₪, ✅) are 1 unit, so plain `len()` accidentally works until an emoji sits before a `￼`.

### 1.6 Every referenced action needs a `UUID`
Any action whose output is consumed later must carry `UUID`. Symptom of omission: the variable shows as "Unknown" in the editor.

---

## 2. HTTP requests & JSON APIs

### 2.1 Raw JSON body: use `WFHTTPBodyType=JSON` + `WFJSONValues`, never `File`
`WFHTTPBodyType=File` with a text variable in `WFRequestVariable` sends a **multipart upload**, so the raw body arrives empty (Notion: "Provide a `parent`…"). Adding `WFFormValues` does not fix it. The bundled `PARAMETER_TYPES.md` advice to use File for deep nesting is wrong for raw-body APIs.

### 2.2 `WFItemType` map — the docs are wrong
`0`=string, `1`=dict, `2`=array, `3`=number, `4`=bool. The bundled docs list `1`=Number / `3`=Dictionary — **swapped**. Verified against golden shortcuts.

Shapes:
- Nested dict value: `{Value: {Value: {WFDictionaryFieldValueItems: […]}, WFSerializationType: WFDictionaryFieldValue}, WFSerializationType: WFDictionaryFieldValue}` (double-wrapped).
- Array value: `{Value: […], WFSerializationType: WFArrayParameterState}`.
- A dict **inside** an array has `WFItemType: 1` and `WFValue`, but **no `WFKey`** — array elements are unkeyed. This is how compound filters (`{"and":[{…},{…}]}`) encode.

### 2.3 Named variables do NOT resolve inside `WFJSONValues`
**Symptom:** The property transmits empty even though the variable is set (real 400: `Link.url … was ""`).

**Cause:** Only **ActionOutput** refs resolve inside a JSON body. Named-variable tokens — especially ones set inside an If/menu branch — do not.

**Fix:** Materialize with a **Get Variable** action immediately before the request and reference *that* output. Give it `CustomOutputName` so you control the output name rather than guessing Get Variable's default. Applies to request URLs too, not just the body.

### 2.4 Key paths in Get Dictionary Value are 1-BASED **[static]**
**Symptom:** `Could not evaluate the key path. In 'properties.Title.title.0', you asked for item 0, but the first item is at index 1.`

**Cause:** The underlying JSON array is 0-indexed, but Shortcuts imposes **1-based** indexing on key paths. Reasoning from the API's semantics gives the wrong answer.

**Fix:** `properties.Title.title.1.plain_text`. Better still, avoid indexed paths entirely: `Get Dictionary Value properties.Title.title` → **Get Item from List (First Item)** → `Get Dictionary Value plain_text`. Three actions, no index convention to get wrong.

### 2.5 Format Date custom patterns
Pattern goes in `WFDateFormat`, **not** `WFDateFormatString` (which is ignored → emits `""`). Also set `WFDateFormatStyle=Custom`, or the editor displays "Short". Feed it a **Date** action output via a `￼` token. For weekday logic use pattern `u` (ISO weekday number), never `EEEE` — that returns a localized day name that is unsafe to string-compare.

### 2.6 You cannot conditionally omit a JSON key
One `WFJSONValues` is a fixed shape. For an optional field (e.g. include `recommended_by` only when provided), **duplicate the whole request action across If/Else branches** — one with the key, one without. Keep the two in sync when editing.

### 2.7 Guard API errors explicitly when the API can 200 an error
Notion returns proper non-2xx codes, so Shortcuts' built-in halt is usually enough. Where an API can return a 200 with an error body, add: `Get Dictionary Value object` → If equals `error` → Alert with `message` → Stop. Cheap, and turns a silent wrong-branch into a visible failure.

---

## 3. Lists, dictionaries & selection

### 3.1 Choose from Menu cannot take a runtime list **[static]**
`is.workflow.actions.choosefrommenu` fixes its items **and** its per-item case branches at build time (`WFMenuItems` + one mode-1 `WFMenuItemTitle` each, exact match, same order). Anything populated from an API response must use **`is.workflow.actions.choosefromlist`** — a single linear action taking `WFInput`, no `GroupingIdentifier`, no branches.

Use Choose from Menu only when the options are known while authoring AND each needs different downstream logic.

### 3.2 Mapping a selection back to its record: build a dictionary
Shortcuts has **no "index of" action**, so the obvious "list of labels + parallel list of values, match by position" approach is unbuildable.

**Fix:** `Dictionary` (empty) → Set Variable; inside the loop `is.workflow.actions.setvalueforkey` (`WFDictionary` = the map variable, key/value as `￼` tokens) → Set Variable back onto the same name. After `Choose from List`, one `Get Dictionary Value` keyed on the chosen text returns the payload.

If labels must be unique (duplicate titles), prefix with `Repeat Index` (`1. Title`) — guaranteed unique, far less fragile than detect-then-suffix.

### 3.3 Compare a Dictionary Value only after a Text action
Comparing a raw `getvalueforkey` output in an If often renders blank and fails. Pass it through **Text** first, then compare (ideally via a named variable). The bundled validator enforces this for conditionals.

### 3.4 Show Result renders a tappable link only for a URL item
**Symptom:** The link shows as dead plain text.

**Cause:** `showresult` was fed a text variable. It only renders a tappable link when its input is a **URL content item**.

**Fix:** Run the value through `is.workflow.actions.url` first and show *that* output. If both an "open it" and a "show it" branch exist, put the URL action **before** the branch so both consume it — moving it into one branch is an easy regression.

### 3.5 Initialize before appending; build accumulators outside loops
Initialize a list before `Append to Variable`. And note `appendvariable` **inside** a Repeat grows the value every pass — if you want one final value, build it outside the loop.

---

## 4. Control flow & loops

### 4.1 A `-` bulleted Comment must immediately precede every control-flow start
Including nested ones. The bundled validator rejects the shortcut otherwise, and it is the single most common Craig Loop failure.

### 4.2 Condition codes that are easy to swap
`0` is-less-than · `2` is-greater-than · `3` is-greater-than-or-equal · `4` string **is** (exact) · `99` **contains** (substring) · `100` has-any-value · `101` has-no-value · `999` does-not-contain. There is **no numeric equals** — use `4` on text, or an Any-of-two `>=`/`<=` block. All codes need an explicit `WFInput` in the `Type=Variable` wrapper.

### 4.3 Repeat Item / Repeat Index are Variables, not ActionOutputs
Reference as `{Type: Variable, VariableName: "Repeat Item"}`. Using an ActionOutput makes it show as "Repeat Results" and fail at runtime. Nested loops use `Repeat Item 2` / `Repeat Index 2`, then 3, 4…

### 4.4 There is no `while`, and modulo is not worth it
For "every Nth round", nest two Repeats (outer × N, inner × 10) and put the check between them. `is.workflow.actions.math` Modulus exists but the validator demands a populated `WFMathOperand` alongside `WFScientificMathOperand` — a shape with no grounded sample.

### 4.5 Dynamic-vs-dynamic string comparison isn't directly expressible
`WFConditionalActionString` compares against a literal or a single token. To compare two runtime values, nest literal-vs-variable Ifs when the possible values are known, rather than guessing at a token-dict shape for the right-hand side.

### 4.6 `exit` works anywhere
Including inside nested Repeat + If. No UUID, empty parameters dict.

---

## 5. Shell scripts & files (macOS)

macOS only. **Run Shell Script, Finder tags (`xattr`), and arbitrary filesystem paths do not exist on iOS** — plan two builds if the automation must run on both.

### 5.1 Never inline a file *object* into a shell script
A Shortcuts file object (Set Name's "Renamed Item", a Photos/file variable) does **not** expand to a POSIX path — you get its display representation, and `shutil.move` fails. Get a real text path, or have the script locate the file itself: `max((os.path.join(root, f) for f in os.listdir(root)), key=os.path.getmtime)`.

### 5.2 Automation input is often the watched FOLDER, not the added file
**Symptom:** The AI describes the folder's contents; moving "the input" tries to move a directory into its own subdirectory (`OSError [Errno 22]`).

**Cause:** For a folder-watch automation, `ExtensionInput` can resolve to the **watched folder**.

**Fix:** Never assume you were handed the file:
```
Get Folder Contents  (WFFolder = Shortcut Input, Recursive = false)
Filter Files         (sort "Last Modified Date", "Latest First", limit 1)
Get Item from List   (First Item)
```
Even better, have the script scan the known directory directly and ignore the input entirely — then the shortcut works both manually and from an automation.

### 5.3 Finder tags need a binary plist + in-process `setxattr`
Writing `com.apple.metadata:_kMDItemUserTags` as an **XML** plist stores something Finder/Spotlight won't read, and `subprocess.run(['xattr', …])` can run yet set nothing — failing **silently** because the return code isn't checked.

```python
import os, plistlib, subprocess, ctypes, ctypes.util
def set_finder_tags(path, tags):
    libc = ctypes.CDLL(ctypes.util.find_library('c'), use_errno=True)
    libc.setxattr.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_void_p,
                              ctypes.c_size_t, ctypes.c_uint32, ctypes.c_int]
    data = plistlib.dumps(list(tags), fmt=plistlib.FMT_BINARY)
    rc = libc.setxattr(path.encode('utf-8'),
                       b'com.apple.metadata:_kMDItemUserTags',
                       data, len(data), 0, 0)
    if rc != 0:
        e = ctypes.get_errno()
        raise SystemExit('Tag write failed: errno %d (%s)' % (e, os.strerror(e)))
    subprocess.run(['/usr/bin/mdimport', path], timeout=10)
```
Non-ASCII tags work fine — encoding is never the problem. macOS auto-creates tags on first use.

### 5.4 Run Shell Script plist schema (undocumented, verified)
`Shell` = interpreter path (`/usr/bin/python3`); `Script` = a `WFTextTokenString` body with `￼` placeholders + `attachmentsByRange` mapping each to a variable. Compute offsets from the *final* assembled string, programmatically.

### 5.5 Saving files
`documentpicker.save` takes its filename from the item's name, so `setitemname` must come first. It **must** get an explicit `WFInput` — without it the shortcut completes, shows its final notification, and **writes nothing, raising no error**. Omit `WFFolder`/`WFFileDestinationPath` entirely (empty strings fail validation; default is iCloud Drive/Shortcuts).

### 5.6 Reading optional state
`documentpicker.open` with `WFFileErrorIfNotFound=false` yields no output instead of aborting; pipe through a `gettext` to coerce to text so the first-run comparison is safe. Compare with code **99 (contains)**, not 4 — a saved file carries a trailing newline.

### 5.7 Folder-watch automations re-trigger themselves
Writing into (or under) the watched folder counts as "items added". Move processed files **out**, enable **Ignore Subfolders**, and avoid interactive actions in anything that can fire unattended.

---

## 6. Runtime & third-party app behaviour

### 6.1 Instagram discards deep links opened from Shortcuts
**Symptom:** `Open URL` on `instagram.com/reel/XXXX` opens the app to the **home feed**. LinkedIn/YouTube/web links through the identical code path work, and tapping the same URL inside another app (Notion) opens the post correctly.

**Cause:** Instagram's own universal-link handling drops the deep link when the URL arrives via Shortcuts. Reproduced with a 3-action probe (Ask → URL → Open URL), so it is not a plist bug. Coercing text → URL object does not help.

**Fix:** Branch on the host (`contains instagram.com`) → **Show Result** fed a URL action output; a manual tap deep-links correctly. Everything else keeps opening directly.
`instagram://media?id=` is not a workaround: it needs the numeric media id, and shortcode→id conversion is 19-digit integer math that Shortcuts loses precision on.

**General lesson:** when one app misbehaves and others don't, suspect the app, and prove it with a minimal probe before editing your shortcut.

### 6.2 Non-blocking Speak Text in a tight loop outlives the shortcut
With `WFSpeakTextWait: False` each pass enqueues an utterance; if speech is slower than the loop, the backlog keeps talking for minutes after `Exit`. This looks exactly like "the stop button doesn't work" — the shortcut *had* stopped, only the audio queue was draining. Same for firing notifications hundreds of times.

**Rule:** inside a fast loop use only actions that complete immediately (vibrate, flashlight, a short blocking sound). Put speech/notifications on an outer loop and keep speech blocking so it self-paces.

**Diagnosing "it didn't stop":** ask which output continues. Flashlight/vibration are hardware and die with the process; speech and notification sounds are queued and don't. If the final notification appeared, it exited — look for a queue, not a broken condition.

### 6.3 An iCloud file is not an IPC channel between running shortcuts
Shortcut B wrote a state file and finished while shortcut A — already running — kept re-reading stale contents forever. Use the **clipboard** for live signalling (`setclipboard` with `WFLocalOnly: True`, `getclipboard` in the polling loop); keep files for slow state only. Have a long-running shortcut stamp its own "armed" marker at startup so a stale signal can't kill it instantly.

### 6.4 Choose from Menu and Show Alert block everything
The instant they appear, loops and noise stop. **Show Alert does not return a choice** — it is informational only (or OK/Cancel). For a real choice use Choose from Menu / Choose from List.

### 6.5 Enum casing is inconsistent
`flashlight.operation` is lowercase `"set"`; `dnd.set.Operation` is capitalized `"Turn"`. Check per action; don't assume.

---

## 7. Signing & distribution

- Signed `.shortcut` exports are **AEA-encrypted** (`AEA1` header). `plutil`, `security cms -D`, `aea decrypt` all fail — the key lives with Apple. **You cannot remix an installed shortcut**: rebuild it, or extend it with a `Run Shortcut` action pointing at a new one. Always archive the unsigned XML — it is the only editable copy you will ever have.
- `shortcuts sign` says **"The file doesn't exist."** for a file that exists → copy the XML to a clean `.shortcut` path and sign that.
- `shortcuts sign` says **"isn't in the correct format."** while validation and `plutil -lint` pass → retry after `plutil -convert binary1`.
- The CLI supports only `run`, `list`, `view`, `sign` — no `import`, `delete`, or `rename`.
- Keep the signed filename equal to the display name (`WFWorkflowName`), no `_signed` suffix. When shipping a variant for testing, change `WFWorkflowName` too or it imports on top of the original.
- Sign `--mode anyone` for anything shared.
- **Secrets:** keep API tokens in a placeholder Text action (`PASTE_TOKEN_HERE`) or a `WFWorkflowImportQuestions` entry, never a literal. Import questions are nicer — they prompt once on import instead of requiring an edit, and survive re-imports.

---

## 8. Debugging tactics that work

1. **Run the static preflight first.** `scripts/preflight_check.py` catches dangling variables, 1-based key-path errors, unbalanced control flow and menu/case mismatches without a device. Two shipped bugs in one shortcut were both statically detectable.
2. **After fixing, re-run everything.** A bug report names one symptom; the file may hold several. Fixing the reported one and re-signing left a second, already-detectable bug in place — and a second failed run.
3. **Instrument before guessing.** A temporary Alert/Notification showing a variable right before the failing step usually reveals the empty value that is the whole bug.
4. **Build a minimal probe.** When a fix fails twice, stop editing the real shortcut and build the smallest thing that reproduces it (3 actions: Ask → URL → Open URL). It tells you whether the bug is yours at all — and it settles arguments that instrumentation can't.
5. **Preserve exactly what the probe proved.** When integrating a verified fix, keep the wiring that made it work. A working probe was reduced to a broken build by dropping the URL action it depended on.
6. **Read the actual error.** Shortcuts' key-path errors name the path *and* the correct index. Notion's errors name the field. The error usually is the answer.
7. **Test the shell/python logic locally first.** The Shortcuts runtime hides stderr and non-zero exits, so a script can "succeed" while doing nothing.
8. **Make silent failures loud.** Check return codes and `raise` with errno so a bad write surfaces.
9. **Ask whether the data source is populated** before assuming a query is broken. Empty results on a day-old system are usually correct.
10. **Untested-but-flagged suspects are bugs.** If a build note says "if X misbehaves, this is the suspect," check it before shipping — that note was written twice and both suspects turned out to be real failures found by the user.
