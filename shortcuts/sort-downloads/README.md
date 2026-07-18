# Sort Downloads

Auto-files every new file in `~/Downloads` into a type subfolder — extension rules for the
obvious cases, on-device **Apple Intelligence** for the rest. No prompts, no cloud.

```
Images · PDFs · Documents · Spreadsheets · Video · Audio · Archives · Software · Design · Other
```

Known extensions are sorted **instantly and offline**. Only files with an unusual extension
are handed to the model, which picks the best folder (or `Other`).

## Files

- `Sort Downloads.shortcut` — signed (`anyone`), double-click to import
- `Sort Downloads.xml` — readable source, in case you want to inspect or tweak the actions

## Requirements

- macOS 26 (Tahoe) or later
- Apple Intelligence enabled (*Settings → Apple Intelligence & Siri*) — only for the
  unusual-extension fallback; rule-sorting works without it

## Setup

1. Double-click `Sort Downloads.shortcut` → **Add Shortcut**. Approve the "runs a script" prompt.
2. Shortcuts → **Automation** → **＋** → **Folder** → pick **Downloads** → event **Items Added**.
3. Turn **ON**: **Run Immediately** (never asks) and **Ignore Subfolders** (stops the type
   folders from re-triggering it).
4. **Next** → choose **Sort Downloads**.

## Behavior

- Merges into folders that already exist; never overwrites (a clash becomes `name 2.ext`).
- The first run also tidies everything already sitting in Downloads.
- Skips partial downloads (`.crdownload`, `.part`, `.download`) and hidden files.

## Customize

Open the shortcut, edit the `CATS` map in the first **Run Shell Script** action (or edit the
`.xml`) to add extensions or folders.

## Caveats

- **macOS only** — uses Run Shell Script (python3); won't run on iPhone/iPad.
- macOS warns on import that the shortcut contains a script. Review the actions, then allow.
- **It moves files.** Test with a throwaway file and a manual run before trusting the automation.
