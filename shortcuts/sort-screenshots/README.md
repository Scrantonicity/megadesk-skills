# Sort Screenshots

Each new screenshot is read by the on-device **Apple Intelligence** vision model, **renamed
from its content**, and filed into a category subfolder under `~/Pictures/Sorted Screenshots`.

```
Text · Web · Social · Design · Finance · Photos · Other
```

One model call per screenshot returns `Category | Name`; the shortcut moves and renames it.
No prompts, no cloud, no menus.

## Files

- `Sort Screenshots.shortcut` — signed (`anyone`), double-click to import
- `Sort Screenshots.xml` — readable source, in case you want to inspect or tweak the actions

## Requirements

- macOS 26 (Tahoe) or later
- Apple Intelligence enabled (*Settings → Apple Intelligence & Siri*)

## Setup

1. Point macOS screenshots at the sorted folder:
   ```bash
   mkdir -p ~/Pictures/"Sorted Screenshots"
   defaults write com.apple.screencapture location ~/Pictures/"Sorted Screenshots"
   killall SystemUIServer
   ```
   (or ⇧⌘5 → **Options** → **Other Location…**)
2. Double-click `Sort Screenshots.shortcut` → **Add Shortcut**. Approve the script prompt.
3. Shortcuts → **Automation** → **＋** → **Folder** → pick **`~/Pictures/Sorted Screenshots`**
   → event **Items Added**.
4. Turn **ON**: **Run Immediately** and **Ignore Subfolders**.
5. **Next** → choose **Sort Screenshots**.

## Behavior

- Renames from content (3–5 words), skipping the word "Screenshot".
- Never overwrites (a name clash becomes `name 2.png`); an unknown category falls back to `Other`.

## Customize

Edit the category list in **both** the **Use Model** prompt and the **Run Shell Script**
action to fit your own buckets.

## Caveats

- **macOS only** — uses Run Shell Script (python3); won't run on iPhone/iPad.
- macOS warns on import that the shortcut contains a script. Review the actions, then allow.
- Needs Apple Intelligence for the vision step.
- **It moves files.** Test with a manual run before trusting the automation.
