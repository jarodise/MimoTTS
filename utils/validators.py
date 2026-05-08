"""Input validation helpers."""
import os
from config import SUPPORTED_CLONE_FORMATS, MAX_CLONE_FILE_SIZE_MB, PRESET_VOICES


def validate_text(text: str) -> tuple[bool, str]:
    """Validate synthesis text is not empty."""
    if not text or not text.strip():
        return False, "合成文本不能为空"
    return True, ""


def validate_clone_file(file_path: str | None) -> tuple[bool, str]:
    """Validate uploaded audio file for voice cloning."""
    if not file_path:
        return False, "请上传音频文件"

    ext = os.path.splitext(file_path)[1].lower()
    if ext not in SUPPORTED_CLONE_FORMATS:
        return False, f"不支持的格式: {ext}，仅支持 MP3 和 WAV"

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > MAX_CLONE_FILE_SIZE_MB:
        return False, f"文件过大: {file_size_mb:.1f}MB，最大支持 {MAX_CLONE_FILE_SIZE_MB}MB"

    return True, ""


def validate_voice_id(voice_id: str) -> bool:
    """Validate preset voice ID exists."""
    if not voice_id:
        return False
    for voices in PRESET_VOICES.values():
        if any(v["id"] == voice_id for v in voices):
            return True
    return False
