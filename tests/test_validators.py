"""Tests for validators module."""
import pytest
import os
import tempfile


def test_validate_text_not_empty():
    """Should reject empty text."""
    from utils.validators import validate_text
    is_valid, error = validate_text("")
    assert is_valid is False
    assert "文本" in error or "不能为空" in error


def test_validate_text_whitespace_only():
    """Should reject whitespace-only text."""
    from utils.validators import validate_text
    is_valid, error = validate_text("   \n\t  ")
    assert is_valid is False


def test_validate_text_valid():
    """Should accept valid text."""
    from utils.validators import validate_text
    is_valid, error = validate_text("你好世界")
    assert is_valid is True
    assert error is None or error == ""


def test_validate_clone_file_no_file():
    """Should reject when no file provided."""
    from utils.validators import validate_clone_file
    is_valid, error = validate_clone_file(None)
    assert is_valid is False
    assert "上传" in error or "文件" in error


def test_validate_clone_file_invalid_format():
    """Should reject unsupported file formats."""
    from utils.validators import validate_clone_file
    with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
        f.write(b"test")
        temp_path = f.name
    try:
        is_valid, error = validate_clone_file(temp_path)
        assert is_valid is False
        assert "格式" in error or "mp3" in error.lower() or "wav" in error.lower()
    finally:
        os.unlink(temp_path)


def test_validate_clone_file_too_large():
    """Should reject files larger than 10MB."""
    from utils.validators import validate_clone_file
    # Create a mock large file (we'll mock the size check)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(b"RIFF" + b"\x00" * 100)
        temp_path = f.name
    try:
        # Patch os.path.getsize to return large size
        import unittest.mock
        with unittest.mock.patch('os.path.getsize', return_value=11 * 1024 * 1024):
            is_valid, error = validate_clone_file(temp_path)
            assert is_valid is False
            assert "10" in error or "过大" in error
    finally:
        os.unlink(temp_path)


def test_validate_clone_file_valid_wav():
    """Should accept valid WAV file."""
    from utils.validators import validate_clone_file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(b"RIFF" + b"\x00" * 100)
        temp_path = f.name
    try:
        is_valid, error = validate_clone_file(temp_path)
        assert is_valid is True
    finally:
        os.unlink(temp_path)


def test_validate_clone_file_valid_mp3():
    """Should accept valid MP3 file."""
    from utils.validators import validate_clone_file
    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        f.write(b"\xff\xfb" + b"\x00" * 100)
        temp_path = f.name
    try:
        is_valid, error = validate_clone_file(temp_path)
        assert is_valid is True
    finally:
        os.unlink(temp_path)


def test_validate_voice_id_valid():
    """Should accept valid preset voice IDs."""
    from utils.validators import validate_voice_id
    assert validate_voice_id("冰糖") is True
    assert validate_voice_id("Mia") is True
    assert validate_voice_id("Dean") is True


def test_validate_voice_id_invalid():
    """Should reject unknown voice IDs."""
    from utils.validators import validate_voice_id
    assert validate_voice_id("unknown_voice") is False
    assert validate_voice_id("") is False
