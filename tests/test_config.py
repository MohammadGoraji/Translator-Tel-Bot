import pytest

from translator_bot.config import Settings


@pytest.fixture
def env():
    # Syntactically valid, deliberately synthetic; never contacts Telegram.
    return {"BOT_TOKEN": "123456789:" + "x" * 35}


def test_only_bot_token_is_required(env):
    settings = Settings.from_env(env)
    assert settings.default_language == "en"
    assert settings.channel_id is None
    assert env["BOT_TOKEN"] not in repr(settings)


@pytest.mark.parametrize("token", ["", "placeholder", "123:short"])
def test_token_validation_does_not_echo_secrets(token):
    with pytest.raises(ValueError, match="BOT_TOKEN") as error:
        Settings.from_env({"BOT_TOKEN": token})
    if token:
        assert token not in str(error.value)


@pytest.mark.parametrize(
    "updates",
    [
        {"DEFAULT_LANGUAGE": "xx"},
        {"CHANNEL_ID": "not-a-number"},
        {"CHANNEL_ID": "-1001234567890"},
        {"ADMIN_ID": "42"},
        {"ADMIN_ID": "0"},
        {"CHANNEL_ID": "-1001234567890", "ADMIN_ID": "-42"},
    ],
)
def test_invalid_settings_fail_early(env, updates):
    with pytest.raises(ValueError):
        Settings.from_env(env | updates)


def test_optional_channel_configuration(env):
    settings = Settings.from_env(env | {"CHANNEL_ID": "-1001234567890", "ADMIN_ID": "42"})
    assert settings.admin_id == 42
    assert settings.channel_id == -1001234567890
