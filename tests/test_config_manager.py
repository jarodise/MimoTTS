"""Tests for config manager."""
import pytest
import os
import tempfile
import shutil


@pytest.fixture
def temp_config_dir():
    """Create a temporary directory for config tests."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


def test_save_api_key(temp_config_dir):
    """Should save API key to config file."""
    from utils.config_manager import ConfigManager
    manager = ConfigManager(config_dir=temp_config_dir)
    manager.save_api_key("test_key_123")
    assert os.path.exists(os.path.join(temp_config_dir, "config.json"))


def test_load_api_key(temp_config_dir):
    """Should load saved API key."""
    from utils.config_manager import ConfigManager
    manager = ConfigManager(config_dir=temp_config_dir)
    manager.save_api_key("test_key_123")

    # Create new instance to test loading
    manager2 = ConfigManager(config_dir=temp_config_dir)
    assert manager2.load_api_key() == "test_key_123"


def test_load_api_key_no_config(temp_config_dir):
    """Should return empty string when no config exists."""
    from utils.config_manager import ConfigManager
    manager = ConfigManager(config_dir=temp_config_dir)
    assert manager.load_api_key() == ""


def test_clear_api_key(temp_config_dir):
    """Should clear saved API key."""
    from utils.config_manager import ConfigManager
    manager = ConfigManager(config_dir=temp_config_dir)
    manager.save_api_key("test_key_123")
    manager.clear_api_key()

    manager2 = ConfigManager(config_dir=temp_config_dir)
    assert manager2.load_api_key() == ""


def test_overwrite_api_key(temp_config_dir):
    """Should overwrite existing API key."""
    from utils.config_manager import ConfigManager
    manager = ConfigManager(config_dir=temp_config_dir)
    manager.save_api_key("old_key")
    manager.save_api_key("new_key")

    manager2 = ConfigManager(config_dir=temp_config_dir)
    assert manager2.load_api_key() == "new_key"
