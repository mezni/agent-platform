from agent_platform.settings import Settings


def test_settings_has_local_database_default() -> None:
    settings = Settings(_env_file=None)
    assert settings.database_url.startswith("postgresql+asyncpg://")
