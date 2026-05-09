from app.core.security import hash_api_key


def test_hash_api_key_is_stable_and_not_raw() -> None:
    raw_key = "secret-test-key"

    hashed = hash_api_key(raw_key)

    assert hashed == hash_api_key(raw_key)
    assert hashed != raw_key
    assert len(hashed) == 64
