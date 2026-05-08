"""Tests for history module."""
import pytest
import os
import json
import tempfile
import shutil


@pytest.fixture
def temp_history_dir():
    """Create a temporary directory for history tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def test_history_manager_initialization(temp_history_dir):
    """HistoryManager should initialize and create index file."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)
    assert os.path.exists(os.path.join(temp_history_dir, "index.json"))


def test_save_preset(temp_history_dir):
    """Should save preset voice synthesis to history."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    # Create a fake audio file
    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    entry_id = manager.save_preset(
        text="你好",
        voice="冰糖",
        style="温柔",
        audio_path=audio_path
    )

    assert entry_id is not None
    assert len(entry_id) > 0


def test_get_recent_presets(temp_history_dir):
    """Should return recent presets in reverse order."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    # Create fake audio file
    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    # Save multiple presets
    manager.save_preset("文本1", "冰糖", "", audio_path)
    manager.save_preset("文本2", "茉莉", "", audio_path)
    manager.save_preset("文本3", "苏打", "", audio_path)

    recent = manager.get_recent_presets(limit=2)
    assert len(recent) == 2
    assert recent[0]["text"] == "文本2"
    assert recent[1]["text"] == "文本3"


def test_save_voice_design(temp_history_dir):
    """Should save voice design synthesis to history."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    entry_id = manager.save_voice_design(
        text="你好",
        voice_description="年轻女性，温柔甜美",
        audio_path=audio_path
    )

    assert entry_id is not None


def test_save_voice_clone(temp_history_dir):
    """Should save voice clone synthesis to history."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    entry_id = manager.save_voice_clone(
        text="你好",
        sample_name="sample.wav",
        style="",
        audio_path=audio_path
    )

    assert entry_id is not None


def test_delete_entry(temp_history_dir):
    """Should delete entry and its audio file."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    entry_id = manager.save_preset("你好", "冰糖", "", audio_path)
    assert os.path.exists(audio_path)

    manager.delete_entry(entry_id)

    # Verify entry removed from index
    recent = manager.get_recent_presets()
    assert len(recent) == 0


def test_load_audio(temp_history_dir):
    """Should return audio path for existing entry."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    entry_id = manager.save_preset("你好", "冰糖", "", audio_path)

    loaded_path = manager.load_audio(entry_id)
    assert loaded_path is not None
    assert os.path.exists(loaded_path)


def test_load_audio_nonexistent(temp_history_dir):
    """Should return None for non-existent entry."""
    from utils.history import HistoryManager
    manager = HistoryManager(history_dir=temp_history_dir)

    loaded_path = manager.load_audio("nonexistent_id")
    assert loaded_path is None


def test_history_persistence(temp_history_dir):
    """Should persist history across manager instances."""
    from utils.history import HistoryManager

    audio_path = os.path.join(temp_history_dir, "test.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio")

    # First instance saves
    manager1 = HistoryManager(history_dir=temp_history_dir)
    manager1.save_preset("你好", "冰糖", "", audio_path)

    # Second instance should load
    manager2 = HistoryManager(history_dir=temp_history_dir)
    recent = manager2.get_recent_presets()
    assert len(recent) == 1
    assert recent[0]["text"] == "你好"
