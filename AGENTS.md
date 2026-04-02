# AGENTS.md - JieSheng Development Guidelines

## Overview

JieSheng (结绳) - Windows operation recording and playback tool.

## Build/Lint/Test Commands

```bash
# Install dependencies (Windows)
pip install -r requirements.txt

# Run the application
python jiesheng/main.py

# Package with PyInstaller
pyinstaller jiesheng.spec

# NSIS installer (requires NSIS installed)
makensis installer/installer.nsi
```

## Project Structure

```
jiesheng/
├── jiesheng/              # Main package
│   ├── core/             # Core modules
│   │   ├── event_capture.py    # Keyboard/mouse capture
│   │   ├── event_playback.py  # Playback engine
│   │   ├── serializer.py      # JSON serialization
│   │   ├── window_monitor.py  # Window monitoring
│   │   ├── clipboard_monitor.py # Clipboard monitoring
│   │   ├── screen_recorder.py # Screen recording
│   │   ├── script_generator.py # Script generation
│   │   └── scheduler.py        # Task scheduler
│   ├── gui/               # GUI module (PyQt-Fluent-Widgets)
│   ├── utils/             # Utilities
│   └── main.py            # Entry point
├── recordings/            # Recording files (.json)
├── scripts/               # Generated scripts (.py)
├── videos/                # Screen recordings
└── installer/             # NSIS installer scripts
```

## Code Style Guidelines

### General Principles
- Write clean code: readability over cleverness
- Keep functions small: single responsibility
- Use meaningful names
- Comment why, not what

### Python Best Practices
```python
# ❌ Mutable default - bug!
def add_item(item, items=[]):
    items.append(item)
    return items

# ✅ Use None as default
def add_item(item, items=None):
    if items is None: items = []
    items.append(item)
    return items

# ❌ Catching too broad
try: result = risky_operation()
except: pass

# ✅ Catch specific exceptions
try: result = risky_operation()
except ValueError as e:
    logger.error(f"Invalid value: {e}")
    raise
```

### Naming Conventions

| Element | Convention | Example |
|---------|------------|---------|
| Files | snake_case | `event_capture.py` |
| Classes | PascalCase | `EventCapture` |
| Functions | snake_case | `start_recording` |
| Constants | UPPER_SNAKE | `MAX_RETRY_COUNT` |
| Variables | snake_case | `recording_events` |

### Import Order
1. Standard library
2. Third-party packages (pynput, PyQt5, mss, etc.)
3. Internal modules (jiesheng.core, jiesheng.gui, jiesheng.utils)

### Error Handling
- Use specific exception types
- Log errors with context
- Provide meaningful messages
- Don't swallow exceptions silently

## Development Notes

### Windows-Specific Features
- Uses pywin32 for Windows API calls
- pynput for global keyboard/mouse hooks
- Requires administrator privileges for global input capture

### Event Types
- MOUSE_MOVE, MOUSE_CLICK, MOUSE_RELEASE, MOUSE_SCROLL
- KEY_PRESS, KEY_RELEASE
- CLIPBOARD (text/image)
- WINDOW_FOCUS, WINDOW_CREATE, WINDOW_DESTROY

### Playback Engine Features
- Resolution adaptation (auto-scale coordinates)
- Speed control (0.1x - 10x)
- Loop playback
- Pause/Resume support

---

*Last updated: 2026-04-02*
