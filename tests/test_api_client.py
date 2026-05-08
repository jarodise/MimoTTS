"""Tests for api_client module."""
import pytest
import base64
import tempfile
import os
from unittest.mock import Mock, patch, MagicMock


def test_client_initialization():
    """Client should initialize with API key."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")
    assert client is not None


def test_build_preset_messages_with_style():
    """Should build messages with style instruction."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")
    messages = client._build_preset_messages(
        text="你好",
        style_instruction="用温柔的语气",
        audio_tag=""
    )
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "用温柔的语气"
    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "你好"


def test_build_preset_messages_with_audio_tag():
    """Should prepend audio tag to text."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")
    messages = client._build_preset_messages(
        text="你好",
        style_instruction="",
        audio_tag="(开心)"
    )
    assert len(messages) == 2
    assert messages[1]["content"] == "(开心)你好"


def test_build_preset_messages_no_style():
    """Should handle empty style instruction."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")
    messages = client._build_preset_messages(
        text="你好",
        style_instruction="",
        audio_tag=""
    )
    assert len(messages) == 2
    assert messages[0]["content"] == ""


def test_build_clone_messages():
    """Should build messages for voice clone."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")
    messages = client._build_clone_messages(
        text="你好",
        style_instruction="用温柔的语气",
        audio_tag=""
    )
    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "用温柔的语气"
    assert messages[1]["role"] == "assistant"
    assert messages[1]["content"] == "你好"


def test_prepare_clone_audio():
    """Should encode audio file to base64 with MIME prefix."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")

    # Create temp WAV file
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(b"RIFF" + b"\x00" * 100)
        temp_path = f.name

    try:
        result = client._prepare_clone_audio(temp_path)
        assert result.startswith("data:audio/wav;base64,")
        # Verify it's valid base64
        base64_part = result.split(",")[1]
        decoded = base64.b64decode(base64_part)
        assert decoded[:4] == b"RIFF"
    finally:
        os.unlink(temp_path)


def test_prepare_clone_audio_mp3():
    """Should detect MP3 MIME type."""
    from api_client import MiMoTTSClient
    client = MiMoTTSClient(api_key="test_key")

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
        f.write(b"\xff\xfb" + b"\x00" * 100)
        temp_path = f.name

    try:
        result = client._prepare_clone_audio(temp_path)
        assert result.startswith("data:audio/mpeg;base64,")
    finally:
        os.unlink(temp_path)


def test_synthesize_with_preset_calls_api():
    """Should call API with correct parameters for preset voice."""
    from api_client import MiMoTTSClient
    from config import MODELS

    client = MiMoTTSClient(api_key="test_key")

    # Mock the OpenAI client
    mock_completion = Mock()
    mock_completion.choices = [Mock()]
    mock_completion.choices[0].message = Mock()
    mock_completion.choices[0].message.audio = Mock()
    mock_completion.choices[0].message.audio.data = base64.b64encode(b"audio_data").decode()

    with patch.object(client.client.chat.completions, 'create', return_value=mock_completion) as mock_create:
        result = client.synthesize_with_preset(
            text="你好",
            voice="冰糖",
            style_instruction="",
            audio_tag=""
        )

        mock_create.assert_called_once()
        call_args = mock_create.call_args
        assert call_args[1]["model"] == MODELS["preset"]
        assert call_args[1]["audio"]["voice"] == "冰糖"
        assert call_args[1]["audio"]["format"] == "wav"
        assert result == b"audio_data"


def test_synthesize_with_design_calls_api():
    """Should call API with correct parameters for voice design."""
    from api_client import MiMoTTSClient
    from config import MODELS

    client = MiMoTTSClient(api_key="test_key")

    mock_completion = Mock()
    mock_completion.choices = [Mock()]
    mock_completion.choices[0].message = Mock()
    mock_completion.choices[0].message.audio = Mock()
    mock_completion.choices[0].message.audio.data = base64.b64encode(b"audio_data").decode()

    with patch.object(client.client.chat.completions, 'create', return_value=mock_completion) as mock_create:
        result = client.synthesize_with_design(
            text="你好",
            voice_description="年轻女性，温柔甜美"
        )

        mock_create.assert_called_once()
        call_args = mock_create.call_args
        assert call_args[1]["model"] == MODELS["design"]
        messages = call_args[1]["messages"]
        assert messages[0]["content"] == "年轻女性，温柔甜美"
        assert messages[1]["content"] == "你好"


def test_synthesize_with_clone_calls_api():
    """Should call API with correct parameters for voice clone."""
    from api_client import MiMoTTSClient
    from config import MODELS

    client = MiMoTTSClient(api_key="test_key")

    mock_completion = Mock()
    mock_completion.choices = [Mock()]
    mock_completion.choices[0].message = Mock()
    mock_completion.choices[0].message.audio = Mock()
    mock_completion.choices[0].message.audio.data = base64.b64encode(b"audio_data").decode()

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        f.write(b"RIFF" + b"\x00" * 100)
        temp_path = f.name

    try:
        with patch.object(client.client.chat.completions, 'create', return_value=mock_completion) as mock_create:
            result = client.synthesize_with_clone(
                text="你好",
                audio_sample_path=temp_path
            )

            mock_create.assert_called_once()
            call_args = mock_create.call_args
            assert call_args[1]["model"] == MODELS["clone"]
            assert call_args[1]["audio"]["voice"].startswith("data:audio/wav;base64,")
    finally:
        os.unlink(temp_path)


def test_api_error_handling_auth():
    """Should handle authentication errors."""
    from api_client import MiMoTTSClient
    import openai

    client = MiMoTTSClient(api_key="invalid_key")

    with patch.object(client.client.chat.completions, 'create', side_effect=openai.AuthenticationError(
        message="Invalid API key",
        response=Mock(status_code=401),
        body=None
    )):
        with pytest.raises(ValueError) as exc_info:
            client.synthesize_with_preset(text="你好", voice="冰糖")
        assert "密钥" in str(exc_info.value) or "key" in str(exc_info.value).lower()


def test_api_error_handling_rate_limit():
    """Should handle rate limit errors."""
    from api_client import MiMoTTSClient
    import openai

    client = MiMoTTSClient(api_key="test_key")

    with patch.object(client.client.chat.completions, 'create', side_effect=openai.RateLimitError(
        message="Rate limit exceeded",
        response=Mock(status_code=429),
        body=None
    )):
        with pytest.raises(ValueError) as exc_info:
            client.synthesize_with_preset(text="你好", voice="冰糖")
        assert "频率" in str(exc_info.value) or "rate" in str(exc_info.value).lower()
