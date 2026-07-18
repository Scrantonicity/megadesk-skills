# Contributing to the Megadesk

Welcome to the megadesk. Bugs, ideas, and new skills are all welcome here.

Whether you're fixing a typo, filing an idea, or adding a whole new skill, here's how it works.

## Ways to help

- **🐛 Found a bug?** [Open an issue](https://github.com/Scrantonicity/megadesk-skills/issues/new?labels=bug) - tell me what broke and how.
- **💡 Got an idea for a skill?** [Request it](https://github.com/Scrantonicity/megadesk-skills/issues/new?labels=enhancement).
- **🛠️ Built something?** Open a Pull Request (see below).

## Adding a skill

Every skill lives in the drawer that fits it. Keep folder names plain and lowercase-with-dashes so people can actually find them.

| Kind of skill | Goes in | Must include |
| :-- | :-- | :-- |
| Claude Code Agent Skill | `claude-skills/<skill-name>/` | a `SKILL.md` with `name` + `description` frontmatter |
| Apple Shortcut | `shortcuts/<shortcut-name>/` | the `.shortcut` file + a short `README.md` |
| Script / automation | `scripts/<script-name>/` | the script + a `README.md` with run steps |

Starting a Claude skill? Copy [`templates/SKILL.md.template`](templates/SKILL.md.template) into your new folder and fill it in.

### Golden rules

1. **One skill per folder.** Self-contained, no surprises.
2. **A README that explains itself.** What it does, what it needs, how to run it.
3. **No secrets.** No API keys, tokens, or personal data committed - check twice.
4. **Keep it working.** If you can't run it, don't ship it.

## Pull request flow

1. Fork the project
2. Create your branch: `git checkout -b skill/amazing-thing`
3. Commit your changes: `git commit -m 'Add amazing thing'`
4. Push the branch: `git push origin skill/amazing-thing`
5. Open a Pull Request and describe what the skill does

That's the whole flow.
