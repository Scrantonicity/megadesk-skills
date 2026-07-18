# 🛠️ scripts

Standalone scripts and glue - the small automations that just get things done.

> Empty for now. The first script pulls up to this drawer soon.

## What lives here

Each script is its own folder, self-contained:

```
scripts/
└── my-script/
    ├── my-script.sh    # (or .py, .js, .zsh - whatever it is)
    └── README.md       # what it does, what it needs, how to run it
```

## The rule for every script

The `README.md` must answer three things before anyone runs it:

1. **What it does** - one honest sentence.
2. **What it needs** - dependencies, permissions, env vars.
3. **How to run it** - the exact command.

No secrets in the script. No surprises when it runs.
