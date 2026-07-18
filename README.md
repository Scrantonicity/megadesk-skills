<a id="readme-top"></a>

<!-- PROJECT SHIELDS -->
[![Stars][stars-shield]][stars-url]
[![Forks][forks-shield]][forks-url]
[![Issues][issues-shield]][issues-url]
[![MIT License][license-shield]][license-url]
[![World's Best Skills][mug-shield]][mug-url]

<!-- PROJECT HEADER -->
<div align="center">

  <img src="assets/megadesk.gif" alt="Megadesk" width="480" />

  <h1>MEGADESK SKILLS</h1>

  <p>
    <b>Two desks are better than one.</b><br />
    Every skill and automation I build and actually use - pulled up to one big megadesk, and shared with everybody.
  </p>

  <p>
    <a href="#whats-on-the-megadesk"><b>Browse Skills »</b></a>
    &nbsp;·&nbsp;
    <a href="https://github.com/Scrantonicity/megadesk-skills/issues/new?labels=bug">Report Bug</a>
    &nbsp;·&nbsp;
    <a href="https://github.com/Scrantonicity/megadesk-skills/issues/new?labels=enhancement">Request a Skill</a>
  </p>

</div>

> *"All I care about is Mega Desk. That is all I care about."* - Dwight Schrute, *The Office* S6E19 ("St. Patrick's Day")

<!-- TABLE OF CONTENTS -->
<details>
  <summary><b>Table of Contents</b></summary>
  <ol>
    <li><a href="#about-the-megadesk">About the Megadesk</a></li>
    <li><a href="#whats-on-the-megadesk">What's on the Megadesk</a></li>
    <li>
      <a href="#getting-started">Getting Started</a>
      <ul>
        <li><a href="#prerequisites">Prerequisites</a></li>
        <li><a href="#installation">Installation</a></li>
      </ul>
    </li>
    <li><a href="#usage">Usage</a></li>
    <li><a href="#contributing">Contributing</a></li>
    <li><a href="#license">License</a></li>
    <li><a href="#contact">Contact</a></li>
    <li><a href="#acknowledgments">Acknowledgments</a></li>
  </ol>
</details>

## About the Megadesk

This is the public home for the skills and automations I make and use every day.

When Dwight Schrute wanted an edge, he pushed his desk together with Jim's and Pam's and declared it the **Mega Desk**. Same idea here: instead of leaving useful little tools scattered across machines, folders, and half-remembered chats, they all pull up to **one desk** - versioned, documented, and free for anyone to grab.

The rule is simple: **every new skill I build gets uploaded here.** So this repo only grows.

Everything is organized by *what kind* of tool it is, so you can walk straight to the drawer you need.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## What's on the Megadesk

Three drawers, one desk. Each folder has its own README explaining what lives there and how to use it.

| Drawer | What's inside | Built with |
| :-- | :-- | :-- |
| 📎 [`claude-skills/`](claude-skills) | [Claude Code](https://claude.com/claude-code) Agent Skills - `SKILL.md` folders that teach Claude a new trick. | ![Claude][claude-badge] |
| ⚡ [`shortcuts/`](shortcuts) | Apple Shortcuts for macOS & iOS - signed `.shortcut` files you can import and run. | ![Apple][apple-badge] |
| 🛠️ [`scripts/`](scripts) | Standalone scripts and glue - the small automations that just get things done. | ![Shell][shell-badge] |

> New drawers get added as the desk grows. Grab a [`templates/`](templates) starter when you build one of your own.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Getting Started

You don't install *the repo* - you grab the one skill you want off the desk. Here's how.

### Prerequisites

Depends on the drawer:

* **Claude skills** → [Claude Code](https://claude.com/claude-code) installed.
* **Shortcuts** → macOS or iOS with the **Shortcuts** app.
* **Scripts** → whatever the script's own README lists (usually just a shell).

### Installation

Clone the whole desk:

```sh
git clone https://github.com/Scrantonicity/megadesk-skills.git
```

…or grab just what you need:

* **A Claude skill** - copy its folder into your skills directory:
  ```sh
  cp -R megadesk-skills/claude-skills/<skill-name> ~/.claude/skills/
  ```
* **A Shortcut** - double-click the `.shortcut` file (or open it on iOS) to import it.
* **A script** - follow the steps in that script's README.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Usage

Each skill documents itself, but the flow is always the same - **open the drawer, read its README, take the tool.**

```sh
# Example: browse the Claude skills, then install one
ls megadesk-skills/claude-skills
cp -R megadesk-skills/claude-skills/<skill-name> ~/.claude/skills/
```

That's it.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contributing

This is my personal megadesk, but the desk is big and the drawers open both ways. Found a bug, have an idea, or built something you think belongs here? Open an issue or a PR.

1. Fork the project
2. Create your branch (`git checkout -b skill/amazing-thing`)
3. Commit your changes (`git commit -m 'Add amazing thing'`)
4. Push the branch (`git push origin skill/amazing-thing`)
5. Open a Pull Request

New to adding a skill? The [Contributing guide](CONTRIBUTING.md) walks through it, and [`templates/`](templates) has a starter to copy.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## License

Distributed under the **MIT License** - take it, use it, remix it. See [`LICENSE`](LICENSE) for details.

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Contact

**Harel** - [@Scrantonicity](https://github.com/Scrantonicity)

Project link: [https://github.com/Scrantonicity/megadesk-skills](https://github.com/Scrantonicity/megadesk-skills)

<p align="right">(<a href="#readme-top">back to top</a>)</p>

## Acknowledgments

* [Best-README-Template](https://github.com/othneildrew/Best-README-Template) - the bones of this page
* [Shields.io](https://shields.io) - the badges up top
* *The Office* - the namesake
* Everyone who grabs a tool off the desk and builds something with it

<p align="right">(<a href="#readme-top">back to top</a>)</p>

<!-- MARKDOWN LINKS & IMAGES -->
[stars-shield]: https://img.shields.io/github/stars/Scrantonicity/megadesk-skills.svg?style=for-the-badge
[stars-url]: https://github.com/Scrantonicity/megadesk-skills/stargazers
[forks-shield]: https://img.shields.io/github/forks/Scrantonicity/megadesk-skills.svg?style=for-the-badge
[forks-url]: https://github.com/Scrantonicity/megadesk-skills/network/members
[issues-shield]: https://img.shields.io/github/issues/Scrantonicity/megadesk-skills.svg?style=for-the-badge
[issues-url]: https://github.com/Scrantonicity/megadesk-skills/issues
[license-shield]: https://img.shields.io/github/license/Scrantonicity/megadesk-skills.svg?style=for-the-badge
[license-url]: https://github.com/Scrantonicity/megadesk-skills/blob/main/LICENSE
[mug-shield]: https://img.shields.io/badge/World%27s_Best-Skills-e8b71a?style=for-the-badge
[mug-url]: https://github.com/Scrantonicity/megadesk-skills
[claude-badge]: https://img.shields.io/badge/Claude-D97757?style=flat&logo=anthropic&logoColor=white
[apple-badge]: https://img.shields.io/badge/Apple_Shortcuts-000000?style=flat&logo=apple&logoColor=white
[shell-badge]: https://img.shields.io/badge/Shell-4EAA25?style=flat&logo=gnubash&logoColor=white
