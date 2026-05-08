"""Tests for config module."""
import pytest


def test_api_base_url():
    """API base URL should be correct."""
    from config import API_BASE_URL
    assert API_BASE_URL == "https://api.xiaomimimo.com/v1"


def test_models_defined():
    """All three TTS models should be defined."""
    from config import MODELS
    assert "preset" in MODELS
    assert "design" in MODELS
    assert "clone" in MODELS
    assert MODELS["preset"] == "mimo-v2.5-tts"
    assert MODELS["design"] == "mimo-v2.5-tts-voicedesign"
    assert MODELS["clone"] == "mimo-v2.5-tts-voiceclone"


def test_preset_voices_structure():
    """Preset voices should have correct structure with all 8 voices."""
    from config import PRESET_VOICES

    # Should have categories
    assert "中文女声" in PRESET_VOICES
    assert "中文男声" in PRESET_VOICES
    assert "英文女声" in PRESET_VOICES
    assert "英文男声" in PRESET_VOICES

    # Each voice should have name, id, description
    for category, voices in PRESET_VOICES.items():
        for voice in voices:
            assert "name" in voice
            assert "id" in voice
            assert "description" in voice

    # Total should be 8 voices
    total = sum(len(v) for v in PRESET_VOICES.values())
    assert total == 8


def test_preset_voice_ids():
    """Preset voice IDs should match API documentation."""
    from config import PRESET_VOICES

    all_ids = []
    for voices in PRESET_VOICES.values():
        all_ids.extend(v["id"] for v in voices)

    assert "冰糖" in all_ids
    assert "茉莉" in all_ids
    assert "苏打" in all_ids
    assert "白桦" in all_ids
    assert "Mia" in all_ids
    assert "Chloe" in all_ids
    assert "Milo" in all_ids
    assert "Dean" in all_ids


def test_style_tags_defined():
    """Style tags should be defined for audio tag control."""
    from config import STYLE_TAGS

    assert "基础情绪" in STYLE_TAGS
    assert "复合情绪" in STYLE_TAGS
    assert "整体语调" in STYLE_TAGS
    assert "音色定位" in STYLE_TAGS
    assert "人设腔调" in STYLE_TAGS
    assert "方言" in STYLE_TAGS
    assert "唱歌" in STYLE_TAGS


def test_clone_constraints():
    """Voice clone constraints should be defined."""
    from config import MAX_CLONE_FILE_SIZE_MB, SUPPORTED_CLONE_FORMATS

    assert MAX_CLONE_FILE_SIZE_MB == 10
    assert ".mp3" in SUPPORTED_CLONE_FORMATS
    assert ".wav" in SUPPORTED_CLONE_FORMATS


def test_audio_constants():
    """Audio output constants should be defined."""
    from config import OUTPUT_SAMPLE_RATE, AUDIO_FORMATS

    assert OUTPUT_SAMPLE_RATE == 24000
    assert "wav" in AUDIO_FORMATS
    assert "pcm16" in AUDIO_FORMATS
