"""Tests for voice preset manager."""
import pytest
import os
import tempfile
import shutil


@pytest.fixture
def temp_preset_dir():
    """Create a temporary directory for preset tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def test_save_voice_design_preset(temp_preset_dir):
    """Should save a voice design preset."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    preset_id = manager.save_voice_design(
        name="温柔女声",
        description="年轻女性，温柔甜美的声音，语速适中"
    )

    assert preset_id is not None
    assert len(preset_id) > 0


def test_save_voice_clone_preset(temp_preset_dir):
    """Should save a voice clone preset with audio file."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    # Create a fake audio file
    audio_path = os.path.join(temp_preset_dir, "sample.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio data")

    preset_id = manager.save_voice_clone(
        name="我的声音",
        audio_path=audio_path
    )

    assert preset_id is not None


def test_list_presets(temp_preset_dir):
    """Should list all saved presets."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    manager.save_voice_design("温柔女声", "年轻女性，温柔甜美")
    manager.save_voice_design("磁性男声", "低沉磁性的男声")

    presets = manager.list_presets()
    assert len(presets) == 2
    names = [p["name"] for p in presets]
    assert "温柔女声" in names
    assert "磁性男声" in names


def test_get_preset(temp_preset_dir):
    """Should get a specific preset by ID."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    preset_id = manager.save_voice_design("温柔女声", "年轻女性，温柔甜美")
    preset = manager.get_preset(preset_id)

    assert preset is not None
    assert preset["name"] == "温柔女声"
    assert preset["type"] == "voice_design"
    assert preset["description"] == "年轻女性，温柔甜美"


def test_get_clone_preset(temp_preset_dir):
    """Should get a voice clone preset with audio path."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    audio_path = os.path.join(temp_preset_dir, "sample.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio data")

    preset_id = manager.save_voice_clone("我的声音", audio_path)
    preset = manager.get_preset(preset_id)

    assert preset is not None
    assert preset["name"] == "我的声音"
    assert preset["type"] == "voice_clone"
    assert os.path.exists(preset["audio_path"])


def test_delete_preset(temp_preset_dir):
    """Should delete a preset."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    preset_id = manager.save_voice_design("温柔女声", "年轻女性，温柔甜美")
    assert len(manager.list_presets()) == 1

    manager.delete_preset(preset_id)
    assert len(manager.list_presets()) == 0
    assert manager.get_preset(preset_id) is None


def test_delete_clone_preset_removes_audio(temp_preset_dir):
    """Should delete audio file when deleting a clone preset."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    audio_path = os.path.join(temp_preset_dir, "sample.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio data")

    preset_id = manager.save_voice_clone("我的声音", audio_path)

    # Get the stored audio path before deletion
    preset = manager.get_preset(preset_id)
    stored_audio = preset["audio_path"]

    manager.delete_preset(preset_id)
    assert not os.path.exists(stored_audio)


def test_preset_persistence(temp_preset_dir):
    """Should persist presets across manager instances."""
    from utils.preset_manager import PresetManager

    manager1 = PresetManager(preset_dir=temp_preset_dir)
    manager1.save_voice_design("温柔女声", "年轻女性，温柔甜美")

    manager2 = PresetManager(preset_dir=temp_preset_dir)
    presets = manager2.list_presets()
    assert len(presets) == 1
    assert presets[0]["name"] == "温柔女声"


def test_list_presets_by_type(temp_preset_dir):
    """Should filter presets by type."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    audio_path = os.path.join(temp_preset_dir, "sample.wav")
    with open(audio_path, "wb") as f:
        f.write(b"fake audio data")

    manager.save_voice_design("温柔女声", "年轻女性，温柔甜美")
    manager.save_voice_clone("我的声音", audio_path)

    design_presets = manager.list_presets(preset_type="voice_design")
    clone_presets = manager.list_presets(preset_type="voice_clone")

    assert len(design_presets) == 1
    assert len(clone_presets) == 1
    assert design_presets[0]["type"] == "voice_design"
    assert clone_presets[0]["type"] == "voice_clone"


def test_duplicate_name_overwrites(temp_preset_dir):
    """Should overwrite preset with same name."""
    from utils.preset_manager import PresetManager
    manager = PresetManager(preset_dir=temp_preset_dir)

    manager.save_voice_design("温柔女声", "描述1")
    manager.save_voice_design("温柔女声", "描述2")

    presets = manager.list_presets()
    assert len(presets) == 1
    assert presets[0]["description"] == "描述2"
