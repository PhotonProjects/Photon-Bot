# Photon Bot

Photon Bot is the Discord bot of **Photon Panel**. It is deliberately small:
it welcomes members, runs the beta tester program, and posts the rules. It
does nothing else — no moderation, no levels, no fun commands, no database.

It is written in **Python** with [discord.py](https://discordpy.readthedocs.io).

## Contents

- [Features](#features)
- [Installation](#installation)
- [Configuration](#configuration)
- [Commands](#commands)
- [Editing the rules](#editing-the-rules)
- [Permissions](#permissions)
- [License](#license)

## Features

| Area | Details |
|---|---|
| Join and leave | One short line in the welcome channel when a member joins or leaves. |
| Beta tester program | `/button` posts a message holding nothing but a button. A member who clicks it gets a private channel in the beta category, seen only by them and the maintainer role. One application per member at a time. |
| Transcripts | `/close` sends the applicant a plain text transcript of their application in direct messages, then deletes the channel. |
| Rules | `/rules` posts the rules as an embed, built from `rules.md`. The file is read on every use, so editing the rules needs no restart. |

Tickets are remembered in the channel topic, so the bot keeps no state of its
own and can be restarted or moved at any time.

## Installation

### Requirements

- Python 3.11 or newer.
- An application created in the
  [Discord developer portal](https://discord.com/developers/applications),
  with the **server members** and **message content** intents enabled in its
  *Bot* tab. The first is needed for the join and leave messages, the second
  for the text of the transcripts.

### The usual way

```bash
python -m pip install -r requirements.txt
cp .env.example .env   # then fill it in
python bot.py
```

### Docker

```bash
cp .env.example .env   # then fill it in
docker compose up -d --build
```

`rules.md` is mounted into the container, so editing it on the host is enough.

## Configuration

Important values are read from environment, or from a `.env` file next to
`bot.py`. For other values, they are stored inside a `.yml` config file which is loaded and compared to a dataclass in python to prevent launching with unproper config.

Environment variables:

| Variable | Meaning |
|---|---|
| `TOKEN` | Bot token of the application. |
| `CONFIG_FILE` | A path from root to the `.yml` config file. |

Config file template:

```yml
main_guild: 1234567891234567891
emojis:
  rulebooktitle: "<:rulebooktitle:1234567891234567891>"
  plus: "<:plus:1234567891234567891>"
  minus: "<:minus:1234567891234567891>"
channels: 
  welcome: 1234567891234567891
categories:
  beta: 1234567891234567891
roles:
  maintainer: 1234567891234567891
  staff: 1234567891234567891
colors:
  primary: 0xFFFFFF
files:
  rules: "{}\\static\\rules.md"
```
> Discord custom emojis are formatted in a special way: `<:name:id>`.

> To change the `.yml` config files keys, you need to update the dataclasses in the `config.py` file.

> To copy an ID, turn on *Settings → Advanced → Developer Mode* in Discord, then
right click a role, a category, an emoji or a channel and pick *Copy ID*.

## Commands

| Command | Who | What it does |
|---|---|---|
| `/button <title>` | `STAFF_ROLE_ID` | Posts a button, labelled with `title`, in the current channel. Clicking it opens an application. |
| `/close` | `MAINTAINER_ROLE_ID` | Used inside an application channel: sends the transcript to the applicant and deletes the channel. |
| `/rules` | `STAFF_ROLE_ID` | Posts the rules embed in the current channel. |

## Editing the rules

`rules.md` is plain Markdown:

```markdown
# Title of the embed

Text shown under the title.

## 1. A rule

What the rule says.
```

The `#` heading becomes the embed title, everything before the first `##` its
description, and every `##` heading one of its fields. Save the file and run
`/rule` again; there is nothing to reload.

Discord caps an embed at 25 fields and 6000 characters in total. Past that,
`/rule` says so instead of posting.

## Permissions

The bot needs, in the beta category: *View Channels*, *Manage Channels*,
*Send Messages* and *Read Message History*; and in the welcome channel:
*Send Messages*. Invite it with the `bot` and `applications.commands` scopes.

## License

Photon Bot is licensed under the GNU Affero General Public License v3.0 — see
[LICENSE](LICENSE).
