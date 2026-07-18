# Clarifying questions by automation category

Ask only the questions that change what you build. Batch them into the host's question UI when available. Lead with the four always-relevant ones, then add the category-specific block that matches the request. If a question has an obvious default, pick it and say so instead of asking.

## Always ask (all shortcuts)

- **Trigger** — manual run, share sheet / Quick Action, or a Personal Automation? If an automation, which: folder change, time of day, screenshot taken, NFC tag, arrive/leave location, Wi-Fi, Bluetooth, focus change, alarm, charger, low power…? The trigger decides whether there's an input at all and what it is.
- **Input** — what does the shortcut start with? (a selected file, clipboard, the automation's item, nothing?) For automations, confirm what the trigger actually passes — don't assume it's the obvious thing (see gotcha #3).
- **Output / effect** — what's the end result the user judges success by? A saved/moved/renamed file, a sent message, a notification, a clipboard value, an opened app/URL?
- **Platform** — macOS or iOS/iPadOS? Gates action availability (Run Shell Script, Finder tags, arbitrary paths = macOS-only). If both, expect two builds.

## Category blocks

### Files & folders (move, rename, sort, tag, convert)
- Exact source and destination paths? (get the real paths, not "my documents")
- Match/rename rule — by content, date, extension, a name pattern?
- macOS Finder tags wanted? Which tags, and do they already exist?
- Overwrite, skip, or de-dupe on name collision?
- Operate on one file (the triggering item) or a batch?

### Screenshots / photos / media
- Where do screenshots/photos land (Desktop, a folder, Photos library)? On macOS they're files; capture location matters.
- Any transform — resize, convert format, annotate, OCR, describe with AI?
- Rename from content (AI/vision) or from metadata (date, app)?
- Save where, and delete the original?

### Web / API / HTTP
- Endpoint URL, method, auth (header? token?), and body shape? Verify against current official docs for anything non-trivial.
- **Credentials: never hardcode.** Ask how the secret should be supplied — an Ask-When-Run prompt, a saved value, or a keychain/entry the user manages. Don't put tokens in the plist.
- What to extract from the response and what to do with it?
- Run interactively (can prompt) or unattended (must not block)?

### Text / clipboard
- Source of the text (clipboard, input, a prompt, a file)?
- Transform — reformat, extract with regex, translate, summarize, template-fill?
- Result to clipboard, a file, a message, or shown?

### Notifications / reminders / calendar
- Exact title/body, and any dynamic values interpolated in?
- Timing — immediate, scheduled, or relative to an event?
- Which list/calendar, and create vs. update existing?

### Home / device / system (macOS)
- Which app/device/setting exactly? Verify the action or AppIntent identifier exists for the target OS.
- Any confirmation step wanted before a destructive or irreversible action?

## Anti-questions (don't ask — just decide)

- Icon glyph and color — resolve automatically; mention the choice.
- Trivial defaults (a `.png` extension, kebab-case vs. sentence-case naming) — pick a sensible one and note it.
- Internal plist details — never surface `WF*` keys, UUIDs, or serialization types to the user.

## After the answers

Reflect back a **3–6 bullet action plan** of the steps the shortcut will take and get a nod before building. Adjusting words is cheap; adjusting a signed plist is not.
