# Shortcuts gotchas — verified failures and fixes

Non-obvious ways macOS/iOS Shortcuts break, each learned by watching a real shortcut fail and fixing it. Format: **symptom → cause → fix**. Read the relevant entry *before* writing that kind of action — every one of these cost multiple debugging rounds to find.

## Table of contents
1. Set Variable silently drops literal strings
2. Don't feed a file *object* into Run Shell Script as text
3. Automation input is often the watched FOLDER, not the added file
4. Finder tags need a binary plist + in-process setxattr (not `subprocess xattr`)
5. Run Shell Script plist schema (undocumented but verified)
6. Signed `.shortcut` exports are AEA-encrypted — unrecoverable
7. Folder-watch automations re-trigger themselves
8. Signing gotchas
9. General debugging tactics that work

---

## 1. Set Variable silently drops literal strings

**Symptom:** A `Set Variable` fed a constant string imports fine, but at runtime the variable is **empty** — downstream steps get `""`. In our case `os.makedirs("")` crashed with the variable blank.

**Cause:** `is.workflow.actions.setvariable` with a bare literal `WFTextTokenString` value (a `string` with no `attachmentsByRange`) does not reliably store the value.

**Fix:** Emit a **Text** action (`is.workflow.actions.gettext`, `WFTextActionText` = the constant) first, then wire *its* output into `Set Variable`'s `WFInput` as a `WFTextTokenAttachment`. In a generator:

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

---

## 2. Don't feed a file *object* into Run Shell Script as text

**Symptom:** A shell script receives what should be a file path but gets something unusable; `shutil.move(src, …)` fails with a path-not-found or invalid-argument error.

**Cause:** Inlining a Shortcuts **file object** (e.g. Set Name's "Renamed Item", or a Photos/file variable) into a Run Shell Script text argument does NOT expand to a POSIX path. You get the object's display representation, not `/Users/…/file.png`.

**Fix:** Get an actual **text path** first, or find the file inside the script. Two reliable routes:
- Have the script locate the file itself in a known directory: `src = max((os.path.join(root,f) for f in os.listdir(root) if …), key=os.path.getmtime)`.
- Or produce the path as text in Shortcuts (see gotcha #3 for why "Get Details of Files → File Path" can betray you on automation input).

---

## 3. Automation input is often the watched FOLDER, not the added file

**Symptom:** A folder/screenshot automation processes the *wrong* thing. AI/vision steps describe the folder's contents instead of the new file; `properties.files` "File Path" returns the base folder; moving "the input" tries to move a directory into its own subdirectory (`OSError [Errno 22] Invalid argument`).

**Cause:** For a **folder-watch Personal Automation** ("when items are added to <folder>"), the Shortcut Input (`ExtensionInput`) can resolve to the **watched folder itself**, not the item that was added. Feeding that straight to any per-file action silently operates on the folder.

**Fix:** Never assume the automation hands you the file. List the folder and pick the newest item explicitly:

```
Get Folder Contents  (WFFolder = Shortcut Input, Recursive = false)
Filter Files         (sort "Last Modified Date", "Latest First", limit 1)
Get Item from List   (WFItemSpecifier = "First Item")
→ now you have the actual newest file; hand THAT to Use Model / move / etc.
```

If you also move the file in a shell script, have the script independently pick the newest matching file in the same root so the naming step and the move step agree on one file. This is also why a plain "File Path of the input" returned the base folder — same root cause.

---

## 4. Finder tags need a binary plist + in-process setxattr

**Symptom:** A Run Shell Script that sets a macOS Finder tag runs with **no error**, but the tag never appears in Finder (`mdls -name kMDItemUserTags` shows `(null)`).

**Causes (two, stacked):**
- Writing `com.apple.metadata:_kMDItemUserTags` as an **XML** plist stores an attribute Finder/Spotlight won't read — it must be a **binary** plist.
- Shelling out to `subprocess.run(['xattr', …])` from inside the Shortcuts runtime can run yet set nothing, and because the return code isn't checked it fails **silently**.

**Fix:** Write the xattr **in-process** via `ctypes` → libc `setxattr` (no external binary, works under the sandbox), as a **binary** plist, and **raise on failure** so a bad write is visible instead of silent. Then `mdimport` so Spotlight/Finder pick it up immediately.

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
    try:
        subprocess.run(['/usr/bin/mdimport', path], timeout=10)
    except Exception:
        pass
```

Notes: non-ASCII tags (Hebrew, emoji) work fine — encoding is never the problem here. macOS auto-creates a tag on first use, so folders/tags don't need to be pre-created; new tags just appear colorless until the user assigns a color in Finder. `mdls` reads the Spotlight index (slightly async — poll ~0.5–2 s in a test); Finder reads the xattr.

---

## 5. Run Shell Script plist schema (undocumented but verified)

The playground references don't spell out `is.workflow.actions.runshellscript`'s keys. Verified working shape:

- `Shell` — interpreter path, e.g. `/usr/bin/python3` or `/bin/bash`.
- `Script` — a `WFTextTokenString` body: `Value.string` with `￼` (U+FFFC) placeholders and `attachmentsByRange` mapping each placeholder offset to a variable/output. This is how you inject Shortcuts variables into the script text.
- The macOS editor also shows an **Input** source and **Pass Input** (to stdin / as arguments) selector; these keys were not needed when variables are inlined via `Script` placeholders. If passing files as arguments, verify the wiring after import.

Compute `attachmentsByRange` offsets from the *final* assembled string (count characters up to each `￼`). Off-by-one here means the wrong variable lands in the wrong spot. Generating the script text in Python and computing offsets programmatically avoids this.

---

## 6. Signed `.shortcut` exports are AEA-encrypted — unrecoverable

**Symptom:** You want to "remix"/edit an existing installed shortcut, but you can't read its actions. `plutil`, `security cms -D`, and `aea decrypt` all fail; the file starts with the bytes `AEA1`.

**Cause:** Exported/signed `.shortcut` files are Apple-Encrypted-Archive signed; the private key needed to decrypt lives with Apple. There is no local way to recover the source plist.

**Fix:** You cannot programmatically edit a signed shortcut. Either (a) rebuild the shortcut from scratch, or (b) have the user open it in Shortcuts.app and describe/screenshot its actions so you can reconstruct it. For extending an existing *automation*, add a **Run Shortcut** action that calls a new shortcut you build — you don't need to touch the original.

---

## 7. Folder-watch automations re-trigger themselves

**Symptom:** An automation that writes into (or under) the folder it watches fires again in a loop, or a background re-fire runs with no user present and crashes because interactive menus never get answered.

**Cause:** Writing a file into the watched folder (or a subfolder) counts as "items added".

**Fix:** Move processed files **out** of the watched root (moving out isn't "added"), and/or enable **"Ignore Subfolders"** on the folder trigger. Avoid interactive actions (Choose from Menu) in a shortcut that can be triggered non-interactively unless you guard for it.

---

## 8. Signing gotchas

From the playground pipeline, seen in practice:
- `shortcuts sign` says **"The file doesn't exist."** for a file that exists → copy the XML to a clean `.shortcut` path and sign that (`cp source.xml /tmp/Name.shortcut`).
- `shortcuts sign` says **"isn't in the correct format."** while the XML passes validation and `plutil -lint` → retry after `plutil -convert binary1` on the `.shortcut` copy.
- The `shortcuts` CLI only supports `run`, `list`, `view`, `sign` — there is no `import`, `delete`, or `rename` subcommand.
- Keep the signed filename equal to the display name — no `_signed` suffix.

---

## 9. General debugging tactics that work

- **Instrument before guessing.** A temporary Notification showing a variable's value right before the failing step usually reveals an empty/None value that is the whole bug.
- **Test the shell/python logic locally** against a dummy file on disk before signing — the Shortcuts runtime hides stderr and non-zero exits, so a script can "succeed" while doing nothing.
- **Make silent failures loud.** Check return codes; `raise` with the errno/message so the shortcut surfaces a real error instead of quietly doing nothing.
- **Read the actual exception line**, not the summary — the file+line in a Python traceback points straight at the failing statement.
- **One file of truth.** If two steps (naming vs. moving) each locate "the file", make them locate the *same* file, or pass one explicitly, so they can't diverge.
