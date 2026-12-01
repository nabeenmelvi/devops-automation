from pathlib import Path
import pytest
from safehash import hash_password, safe_join, verify_password


def test_hash_and_verify_roundtrip():
    salt_hex, digest_hex = hash_password("correct-horse-battery")
    assert len(bytes.fromhex(salt_hex)) == 16
    assert len(bytes.fromhex(digest_hex)) == 32
    assert verify_password("correct-horse-battery", salt_hex, digest_hex) is True
    assert verify_password("wrong-password", salt_hex, digest_hex) is False


def test_random_salts_differ():
    s1, d1 = hash_password("same-pass")
    s2, d2 = hash_password("same-pass")
    assert s1 != s2 and d1 != d2


def test_deterministic_with_explicit_salt():
    s1, d1 = hash_password("secret", b"0123456789abcdef")
    s2, d2 = hash_password("secret", b"0123456789abcdef")
    assert (s1, d1) == (s2, d2)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        hash_password("")
    with pytest.raises(ValueError):
        hash_password("abc", b"")
    assert verify_password("", "00", "00") is False
    assert verify_password("abc", "not-hex", "00") is False


def test_safe_join(tmp_path: Path):
    p = safe_join(tmp_path, "sub/file.txt")
    assert p == (tmp_path.resolve() / "sub" / "file.txt")
    for bad in ("", "/etc/passwd", "../outside.txt", "a/../../outside.txt"):
        with pytest.raises(ValueError):
            safe_join(tmp_path, bad)
