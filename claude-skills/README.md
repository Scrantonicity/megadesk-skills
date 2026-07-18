# 📎 claude-skills

Claude Code **Agent Skills** - folders that teach [Claude Code](https://claude.com/claude-code) a new trick.

> Empty for now. The first skill pulls up to this drawer soon.

## What a skill looks like

Each skill is its own folder with a `SKILL.md` at the root. The frontmatter is what matters - `name` and `description` are how Claude decides when to reach for it.

```
claude-skills/
└── my-skill/
    ├── SKILL.md          # required - name + description frontmatter, then instructions
    ├── scripts/          # optional - helper scripts the skill runs
    └── references/       # optional - docs the skill loads on demand
```

`SKILL.md` frontmatter:

```markdown
---
name: my-skill
description: One line on what it does and WHEN to use it - this is the trigger.
---

Instructions for Claude go here.
```

Starting one? Copy [`../templates/SKILL.md.template`](../templates/SKILL.md.template) into a new folder here.

## Install a skill from this drawer

```sh
cp -R claude-skills/<skill-name> ~/.claude/skills/
```

Then it's available in Claude Code. That's the whole ceremony.
