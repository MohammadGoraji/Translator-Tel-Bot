# Translator Bot

**Five languages. One Telegram conversation.**

[![CI](https://github.com/MohammadGoraji/Translator-Tel-Bot/actions/workflows/ci.yml/badge.svg)](https://github.com/MohammadGoraji/Translator-Tel-Bot/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)
![Telegram](https://img.shields.io/badge/Telegram-Bot-26A5E4?logo=telegram&logoColor=white)

A lightweight Telegram bot for translating everyday text, cleaning up Persian
letters and spacing, and taking the occasional dad-joke break. Built with async
Python, explicit configuration, and no automatic forwarding of private messages.

**[Quick start](#quick-start) · [Commands](#commands) · [Configuration](#configuration) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)**

> **Existing deployments:** a bot token was exposed in an earlier committed `.env`.
> Revoke it in [@BotFather](https://t.me/BotFather) and deploy a replacement before
> running the bot. Removing the file from the latest version does not revoke the
> token or erase Git history. See [the security notice](SECURITY.md).

## What it does

| Feature | Details |
| --- | --- |
| Translation | English, Persian, German, Spanish, and French; source language detected by the provider |
| Language picker | Inline buttons with a separate selection for each user |
| Persian cleanup | Normalizes `ي/ى → ی`, `ك → ک`, extra spaces, and kashida; preserves Latin text and half-spaces |
| Long replies | Splits translated output into Telegram-safe chunks, including emoji |
| Small extras | `/joke`, `/help`, `/stop`, and optional owner-only channel publishing |
| Predictable failures | Network timeouts, friendly errors, and logs that omit message content and tokens |

```text
You  /translate
Bot  Choose your target language: [English] [فارسی] [Deutsch] [Español] [Français]
You  [فارسی] → Hello, how are you?
Bot  سلام، چطوری؟

You  /fixpersian كتاب من
Bot  کتاب من
```

The conversation above is illustrative; translation wording depends on the provider.

## Quick start

Requires **Python 3.11+**, a Telegram bot token, and network access to Telegram and
the translation service. Start a private conversation with your bot after launching it.

### 1. Clone and install

```bash
git clone https://github.com/MohammadGoraji/Translator-Tel-Bot.git
cd Translator-Tel-Bot
python -m venv .venv
```

Activate your environment:

```bash
# macOS / Linux
source .venv/bin/activate
```

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

Then install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### 2. Configure

Copy `.env.example` to `.env` (`cp .env.example .env` on macOS/Linux, or
`Copy-Item .env.example .env` in PowerShell). Open `.env` locally and set
`BOT_TOKEN` to a **new, unexposed token** from [@BotFather](https://t.me/BotFather).

Leave `CHANNEL_ID` and `ADMIN_ID` empty unless you need channel publishing.
Never put credentials in Python files or commit your `.env`.

### 3. Run

```bash
python -m translator_bot
```

`python main.py` also works. The command menu is registered automatically on
startup. Press **Ctrl+C** to stop. Run only one polling instance per bot token.

## Commands

| Command | Behavior |
| --- | --- |
| `/start` or `/help` | Show commands and the translation privacy notice |
| `/translate` | Choose a language, then translate subsequent text messages |
| `/fixpersian <text>` | Normalize the supplied text immediately |
| `/fixpersian` | Enter Persian cleanup mode for subsequent messages |
| `/stop` | Clear translation or cleanup mode |
| `/joke` | Fetch an English dad joke |
| `/share <text>` | Owner only: publish exactly this text to the configured channel |

The bot handles **private text chats**. It does not process group conversations,
photos, voice messages, or documents. Mode and language preferences live in memory
and reset when the process restarts.

## Configuration

| Variable | Required | Default | Purpose |
| --- | --- | --- | --- |
| `BOT_TOKEN` | Yes | — | New bot token issued by BotFather |
| `DEFAULT_LANGUAGE` | No | `en` | `en`, `fa`, `de`, `es`, or `fr` |
| `CHANNEL_ID` | No | Empty | Numeric destination channel ID for explicit `/share` |
| `ADMIN_ID` | No | Empty | Positive numeric Telegram ID allowed to use `/share` |

Set **both** channel settings or neither. The bot must have permission to post in
the destination channel. Regular users cannot publish to it. Environment variables
supplied by your host take precedence over `.env` values.

## Privacy and limitations

- Text submitted in translation mode is sent to Google's translation service via
  [googletrans](https://pypi.org/project/googletrans/), an **unofficial** client.
  It may be rate-limited or stop working when upstream behavior changes; there is
  no availability guarantee. This is not the official Google Cloud Translation API.
- Persian cleanup runs locally. Joke requests go to icanhazdadjoke.com and do not
  include chat text.
- The application does not store message content, log it, or forward incoming
  private messages. Telegram and external providers apply their own data policies.
- `/share` publishes only text explicitly submitted by the configured bot owner.
  The former automatic forwarding behavior has been removed.
- Do not send passwords, tokens, confidential documents, or sensitive personal data.

## Project layout

```text
translator_bot/
├── app.py          Application startup and handler registration
├── config.py       Validated environment settings
├── handlers.py     Commands and per-user modes
├── services.py     Async translation and joke providers
└── text.py         Persian normalization and message splitting
tests/              Offline regression tests
scripts/            Credential guard for tracked files
.github/            CI and dependency update configuration
.env.example        Safe configuration template
main.py             Compatibility entry point
```

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
python scripts/check_secrets.py
```

Tests use mocked services and synthetic configuration, so no live Telegram token
is required. CI runs linting, formatting, dependency validation, tests, and a
heuristic credential check on Python 3.11–3.13. The credential check covers the
current tracked files, **not historical commits**.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow and
[SECURITY.md](SECURITY.md) for reporting vulnerabilities and handling credentials.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `Set BOT_TOKEN...` on startup | Create `.env` beside `main.py` and set a new token |
| Telegram authentication failure | Verify the token locally; revoke it if it was exposed |
| Conflict while polling | Stop the other process or deployment using the same bot token |
| Translation temporarily unavailable | Check connectivity and try later; the unofficial provider may be unavailable |
| No response in a group | Start a private chat with the bot |
| `/share` is unavailable | Set both channel IDs and use the configured owner's account |
