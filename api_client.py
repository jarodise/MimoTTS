"""MiMo TTS API client wrapper."""
import base64
import os
import openai
from config import API_BASE_URL, MODELS


class MiMoTTSClient:
    """Client for MiMo TTS API."""

    def __init__(self, api_key: str):
        self.client = openai.OpenAI(
            api_key=api_key,
            base_url=API_BASE_URL
        )

    def synthesize_with_preset(
        self,
        text: str,
        voice: str,
        style_instruction: str = "",
        audio_tag: str = "",
        audio_format: str = "wav"
    ) -> bytes:
        """Synthesize speech using preset voice."""
        messages = self._build_preset_messages(text, style_instruction, audio_tag)
        return self._call_api(MODELS["preset"], messages, audio_format, voice=voice)

    def synthesize_with_design(
        self,
        text: str,
        voice_description: str,
        audio_format: str = "wav"
    ) -> bytes:
        """Synthesize speech with custom voice design."""
        messages = [
            {"role": "user", "content": voice_description},
            {"role": "assistant", "content": text}
        ]
        return self._call_api(MODELS["design"], messages, audio_format)

    def synthesize_with_clone(
        self,
        text: str,
        audio_sample_path: str,
        style_instruction: str = "",
        audio_tag: str = "",
        audio_format: str = "wav"
    ) -> bytes:
        """Synthesize speech using cloned voice from audio sample."""
        voice_base64 = self._prepare_clone_audio(audio_sample_path)
        messages = self._build_clone_messages(text, style_instruction, audio_tag)
        return self._call_api(MODELS["clone"], messages, audio_format, voice=voice_base64)

    def _build_preset_messages(self, text: str, style_instruction: str, audio_tag: str) -> list:
        """Build message array for preset voice synthesis."""
        messages = []
        messages.append({"role": "user", "content": style_instruction})
        content = f"{audio_tag}{text}" if audio_tag else text
        messages.append({"role": "assistant", "content": content})
        return messages

    def _build_clone_messages(self, text: str, style_instruction: str, audio_tag: str) -> list:
        """Build message array for voice clone synthesis."""
        messages = []
        messages.append({"role": "user", "content": style_instruction})
        content = f"{audio_tag}{text}" if audio_tag else text
        messages.append({"role": "assistant", "content": content})
        return messages

    def _prepare_clone_audio(self, file_path: str) -> str:
        """Read audio file and encode to base64 with MIME prefix."""
        ext = os.path.splitext(file_path)[1].lower()
        mime_type = "audio/wav" if ext == ".wav" else "audio/mpeg"

        with open(file_path, "rb") as f:
            audio_bytes = f.read()

        base64_data = base64.b64encode(audio_bytes).decode("utf-8")
        return f"data:{mime_type};base64,{base64_data}"

    def _call_api(self, model: str, messages: list, audio_format: str, voice: str = None) -> bytes:
        """Make API call and return decoded audio bytes."""
        audio_params = {"format": audio_format}
        if voice:
            audio_params["voice"] = voice

        try:
            completion = self.client.chat.completions.create(
                model=model,
                messages=messages,
                audio=audio_params
            )
            return base64.b64decode(completion.choices[0].message.audio.data)
        except openai.AuthenticationError:
            raise ValueError("API 密钥无效，请检查您的 MIMO_API_KEY")
        except openai.BadRequestError as e:
            raise ValueError(f"请求参数错误: {str(e)}")
        except openai.RateLimitError:
            raise ValueError("API 调用频率超限，请稍后重试")
        except Exception as e:
            raise ValueError(f"API 调用失败: {str(e)}")
