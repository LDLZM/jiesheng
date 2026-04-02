import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".jiesheng"
CONFIG_FILE = CONFIG_DIR / "config.json"
CONFIG_DIR.mkdir(exist_ok=True)

DEFAULT_CONFIG = {
    "recording": {
        "sample_interval": 100,
        "save_mouse_move": False,
        "max_resolution": {"width": 1920, "height": 1080},
        "path": ""
    },
    "playback": {
        "default_speed": 1.0,
        "default_loop": 1
    },
    "screen_recorder": {
        "fps": 10,
        "quality": 80
    },
    "shortcuts": {
        "start_recording": "F9",
        "stop_recording": "Ctrl+Q",
        "start_playback": "F10",
        "export_script": "F11",
        "stop_playback": "Escape"
    },
    "general": {
        "auto_start": False,
        "minimize_to_tray": True
    }
}

class Config:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaded = False
        return cls._instance
    
    def __init__(self):
        if self._loaded:
            return
        self._loaded = True
        self._config = self._load()
    
    def _load(self) -> dict:
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()
    
    def save(self):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self._config, f, indent=4, ensure_ascii=False)
    
    def get(self, key: str, default=None):
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    def set(self, key: str, value):
        keys = key.split(".")
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    def get_shortcut(self, action: str) -> str:
        return self.get(f"shortcuts.{action}", DEFAULT_CONFIG["shortcuts"].get(action, ""))
    
    def set_shortcut(self, action: str, key: str):
        self.set(f"shortcuts.{action}", key)

config = Config()
