from app.core.security import hash_password, verify_password


def test_password_hashing():
    password = "SecurePassword123!"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_rejected():
    password = "SecurePassword123!"
    hashed = hash_password(password)

    assert not verify_password(
        "WrongPassword123!",
        hashed,
    )


def test_password_hashes_are_unique():
    password = "SecurePassword123!"

    first_hash = hash_password(password)
    second_hash = hash_password(password)

    assert first_hash != second_hash
    assert verify_password(password, first_hash)
    assert verify_password(password, second_hash)
