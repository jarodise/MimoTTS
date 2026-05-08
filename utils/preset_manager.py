"""Voice preset management for saving custom voices."""
import json
import os
import uuid
import shutil
from datetime import datetime


class PresetManager:
    """Manages custom voice presets (voice design and voice clone)."""

    def __init__(self, preset_dir: str = None):
        if preset_dir is None:
            preset_dir = os.path.join(os.path.expanduser("~"), ".mimo_tts", "presets")
        self.preset_dir = preset_dir
        self.audio_dir = os.path.join(preset_dir, "audio")
        self.index_file = os.path.join(preset_dir, "index.json")
        os.makedirs(self.audio_dir, exist_ok=True)
        self._load_index()

    def _load_index(self):
        """Load or create preset index."""
        if os.path.exists(self.index_file):
            with open(self.index_file, "r", encoding="utf-8") as f:
                self.index = json.load(f)
        else:
            self.index = {}
            self._save_index()

    def _save_index(self):
        """Save preset index to disk."""
        with open(self.index_file, "w", encoding="utf-8") as f:
            json.dump(self.index, f, ensure_ascii=False, indent=2)

    def _find_by_name(self, name: str) -> str | None:
        """Find preset ID by name."""
        for preset_id, preset in self.index.items():
            if preset["name"] == name:
                return preset_id
        return None

    def save_voice_design(self, name: str, description: str) -> str:
        """Save a voice design preset."""
        # Check if name exists, overwrite if so
        existing_id = self._find_by_name(name)
        if existing_id:
            preset_id = existing_id
        else:
            preset_id = str(uuid.uuid4())

        self.index[preset_id] = {
            "id": preset_id,
            "name": name,
            "type": "voice_design",
            "description": description,
            "created_at": datetime.now().isoformat()
        }
        self._save_index()
        return preset_id

    def save_voice_clone(self, name: str, audio_path: str) -> str:
        """Save a voice clone preset with audio file."""
        # Check if name exists, overwrite if so
        existing_id = self._find_by_name(name)
        if existing_id:
            # Delete old audio file if exists
            old_preset = self.index.get(existing_id)
            if old_preset and "audio_file" in old_preset:
                old_audio = os.path.join(self.audio_dir, old_preset["audio_file"])
                if os.path.exists(old_audio):
                    os.remove(old_audio)
            preset_id = existing_id
        else:
            preset_id = str(uuid.uuid4())

        # Copy audio file
        ext = os.path.splitext(audio_path)[1]
        audio_filename = f"{preset_id}{ext}"
        dest_path = os.path.join(self.audio_dir, audio_filename)
        shutil.copy2(audio_path, dest_path)

        self.index[preset_id] = {
            "id": preset_id,
            "name": name,
            "type": "voice_clone",
            "audio_file": audio_filename,
            "created_at": datetime.now().isoformat()
        }
        self._save_index()
        return preset_id

    def list_presets(self, preset_type: str = None) -> list:
        """List all presets, optionally filtered by type."""
        presets = list(self.index.values())
        if preset_type:
            presets = [p for p in presets if p["type"] == preset_type]
        return sorted(presets, key=lambda p: p.get("created_at", ""), reverse=True)

    def get_preset(self, preset_id: str) -> dict | None:
        """Get a specific preset by ID."""
        if preset_id not in self.index:
            return None

        preset = self.index[preset_id].copy()

        # Add full audio path for clone presets
        if preset["type"] == "voice_clone" and "audio_file" in preset:
            preset["audio_path"] = os.path.join(self.audio_dir, preset["audio_file"])

        return preset

    def delete_preset(self, preset_id: str) -> bool:
        """Delete a preset and its audio file if applicable."""
        if preset_id not in self.index:
            return False

        preset = self.index[preset_id]

        # Delete audio file if exists
        if "audio_file" in preset:
            audio_path = os.path.join(self.audio_dir, preset["audio_file"])
            if os.path.exists(audio_path):
                os.remove(audio_path)

        del self.index[preset_id]
        self._save_index()
        return True
