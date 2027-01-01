# Security

## Previously committed credentials

A real bot credential was committed in the repository's earlier `.env` and `main.py` files.
Treat that credential as compromised. Removing the file from the current tree
does **not** remove it from Git history, forks, cached copies, or existing clones.

The bot owner must revoke the old token with **@BotFather → `/revoke`**, obtain a
replacement, and update the deployment's environment. Do not open a public issue
containing either token. Until rotated, the previously exposed token may remain usable.

This cleanup does not rewrite published history. History cleanup, if needed after
rotation, requires coordination with everyone who has cloned or forked the project.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting if enabled. Otherwise contact the
maintainer privately through their GitHub profile. Public issues should contain
only a high-level description, with credentials and personal information removed.

## Deployment practices

- Keep `.env` local; use `.env.example` as the template.
- Inject production credentials through the host's secret settings.
- Never paste tokens into code, screenshots, logs, pull requests, or issue bodies.
- Keep HTTP debug logging disabled: Telegram API request URLs contain the bot token.
- Translation text is sent to Google's unofficial translation endpoint. Do not use
  this bot for confidential, regulated, or credential-bearing text.
- No automatic forwarding, message database, or message-content logging is enabled.
  Telegram and translation providers have their own data policies.
- `/share` is explicit, disabled by default, and restricted to the configured owner.
- The included credential checker is a narrow heuristic for the current tracked
  files. It does not audit history or replace GitHub secret scanning.
