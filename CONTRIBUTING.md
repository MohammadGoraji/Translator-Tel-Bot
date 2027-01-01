# Contributing

Keep changes small, explain the behavior they improve, and include a regression
test when fixing a bug. Please discuss larger features in an issue first.

## Local checks

Use Python 3.11 or later in a virtual environment:

```bash
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
python scripts/check_secrets.py
```

Tests mock translation, Telegram, and joke services. No bot token or network
access is required to run them. Never use real credentials as test fixtures.

The credential checker inspects files listed by Git, so stage new files locally
before relying on it. It prints file names and finding types, never secret values.

Follow the existing module boundaries: configuration in `config.py`, network
providers in `services.py`, pure transformations in `text.py`, and Telegram
interaction in `handlers.py`. Keep imports free from network or startup side effects.

Security-sensitive reports belong in the private process described in [SECURITY.md](SECURITY.md).
