# ⚡ shortcuts

Apple **Shortcuts** for macOS & iOS - import them, run them, done.

> Empty for now. The first shortcut pulls up to this drawer soon.

## What lives here

Each shortcut is its own folder:

```
shortcuts/
└── my-shortcut/
    ├── My Shortcut.shortcut   # the signed, importable file
    └── README.md              # what it does + how to run it
```

## Using one

- **macOS** - double-click the `.shortcut` file to import it into the Shortcuts app.
- **iOS** - open the file (AirDrop, iCloud, or a download) and tap to add it.

## Sharing one (the AEA gotcha)

On recent macOS/iOS, a shortcut you export or share comes out as an **AEA-signed** archive tied to *you* - which means a raw exported file won't always import cleanly for other people.

To produce a file **anyone** can import, sign it in "anyone" mode with the `shortcuts` CLI:

```sh
shortcuts sign --mode anyone --input "My Shortcut.shortcut" --output "My Shortcut.signed.shortcut"
```

Commit the **`anyone`-signed** file so strangers can actually use it. (An unsigned or personally-signed export will trip an "unable to import" error on someone else's device.)
