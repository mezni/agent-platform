from agent_platform.modules.identity.security import (
    generate_api_key,
    hash_api_key,
    hash_password,
    verify_password,
)


def test_password_hash_round_trip() -> None:
    hashed = hash_password("correct-horse-battery-staple")
    assert hashed != "correct-horse-battery-staple"
    assert verify_password("correct-horse-battery-staple", hashed)
    assert not verify_password("incorrect-password", hashed)


def test_api_key_generation_and_hashing() -> None:
    first = generate_api_key()
    second = generate_api_key()
    assert first.startswith("ap_live_")
    assert first != second
    assert hash_api_key(first) != first
    assert hash_api_key(first) == hash_api_key(first)
