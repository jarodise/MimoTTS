"""History save/load functionality."""
import json
import os
import uuid
import shutil
from datetime import datetime


class HistoryManager:
    """Manages synthesis history with audio file storage."""

    def __init__(self, history_dir: str = "history"):
        self.history_dir = history_dir
        os.makedirs(history_dir, exist_ok=True)
        self.index_file = os.path.join(history_dir, "index.json")
        self._load_index()

    def _load_index(self):
        """Load or create history index."""
        if os.path.exists(self.index_file):
            with open(self.index_file, "r", encoding="utf-8") as f:
                self.index = json.load(f)
        else:
            self.index = {"presets": [], "designs": [], "clones": []}
            self._save_index()

    def _save_index(self):
        """Save history index to disk."""
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)

    def _copy_audio(self, source_path: str, entry_id: str) -> str:
        """Copy audio file to history directory."""
        ext = os.path.splitext(source_path)[1]
        dest_filename = f"{entry_id}{ext}"
        dest_path = os.path.join(self.history_dir, dest_filename)
        shutil.copy2(source_path, dest_path)
        return dest_filename

    def save_preset(self, text: str, voice: str, style: str, audio_path: str) -> str:
        """Save a preset voice synthesis to history."""
        entry_id = str(uuid.uuid4())
        audio_file = self._copy_audio(audio_path, entry_id)

        entry = {
            "id": entry_id,
            "timestamp": datetime.now().isoformat(),
            "type": "preset",
            "text": text,
            "voice": voice,
            "style": style,
            "audio_file": audio_file
        }
        self.index["presets"].append(entry)
        self._save_index()
        return entry_id

    def save_voice_design(self, text: str, voice_description: str, audio_path: str) -> str:
        """Save a voice design synthesis to history."""
        entry_id = str(uuid.uuid4())
        audio_file = self._copy_audio(audio_path, entry_id)

        entry = {
            "id": entry_id,
            "timestamp": datetime.now().isoformat(),
            "type": "design",
            "text": text,
            "voice_description": voice_description,
            "audio_file": audio_file
        }
        self.index["designs"].append(entry)
        self._save_index()
        return entry_id

    def save_voice_clone(self, text: str, sample_name: str, style: str, audio_path: str) -> str:
        """Save a voice clone synthesis to history."""
        entry_id = str(uuid.uuid4())
        audio_file = self._copy_audio(audio_path, entry_id)

        entry = {
            "id": entry_id,
            "timestamp": datetime.now().isoformat(),
            "type": "clone",
            "text": text,
            "sample_name": sample_name,
            "style": style,
            "audio_file": audio_file
        }
        self.index["clones"].append(entry)
        self._save_index()
        return entry_id

    def get_recent_presets(self, limit: int = 10) -> list:
        """Get recent preset voice syntheses."""
        return self.index["presets"][-limit:]

    def get_recent_designs(self, limit: int = 10) -> list:
        """Get recent voice design syntheses."""
        return self.index["designs"][-limit:]

    def get_recent_clones(self, limit: int = 10) -> list:
        """Get recent voice clone syntheses."""
        return self.index["clones"][-limit:]

    def load_audio(self, entry_id: str) -> str | None:
        """Load audio file path for a history entry."""
        for category in ["presets", "designs", "clones"]:
            for entry in self.index[category]:
                if entry["id"] == entry_id:
                    audio_path = os.path.join(self.history_dir, entry["audio_file"])
                    if os.path.exists(audio_path):
                        return audio_path
        return None

    def delete_entry(self, entry_id: str) -> bool:
        """Delete a history entry and its audio file."""
        for category in ["presets", "designs", "clones"]:
            for i, entry in enumerate(self.index[category]):
                if entry["id"] == entry_id:
                    # Delete audio file
                    audio_path = os.path.join(self.history_dir, entry["audio_file"])
                    if os.path.exists(audio_path):
                        os.remove(audio_path)
                    # Remove from index
                    self.index[category].pop(i)
                    self._save_index()
                    return True
        return False
