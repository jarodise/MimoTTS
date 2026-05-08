"""Configuration manager for persisting settings."""
import json
import os


class ConfigManager:
    """Manages persistent configuration like API keys."""

    def __init__(self, config_dir: str = None):
        if config_dir is None:
            config_dir = os.path.join(os.path.expanduser("~"), ".mimo_tts")
        self.config_dir = config_dir
        self.config_file = os.path.join(config_dir, "config.json")
        os.makedirs(config_dir, exist_ok=True)

    def _load_config(self) -> dict:
        """Load config from file."""
        if os.path.exists(self.config_file):
            with open(self.config_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_config(self, config: dict):
        """Save config to file."""
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)

    def save_api_key(self, api_key: str):
        """Save API key to config."""
        config = self._load_config()
        config["api_key"] = api_key
        self._save_config(config)

    def load_api_key(self) -> str:
        """Load API key from config."""
        config = self._load_config()
        return config.get("api_key", "")

    def clear_api_key(self):
        """Clear saved API key."""
        config = self._load_config()
        config.pop("api_key", None)
        self._save_config(config)
