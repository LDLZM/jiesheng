import time
import threading
from typing import Callable, List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from enum import Enum

import pynput
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Controller as KeyboardController

from jiesheng.utils.logger import get_logger
from jiesheng.utils.config import config

logger = get_logger(__name__)


class EventType(Enum):
    MOUSE_MOVE = "mouse_move"
    MOUSE_CLICK = "mouse_click"
    MOUSE_RELEASE = "mouse_release"
    MOUSE_SCROLL = "mouse_scroll"
    KEY_PRESS = "key_press"
    KEY_RELEASE = "key_release"
    CLIPBOARD = "clipboard"
    WINDOW_FOCUS = "window_focus"
    WINDOW_CREATE = "window_create"
    WINDOW_DESTROY = "window_destroy"


@dataclass
class Event:
    id: int
    timestamp: float
    type: EventType
    data: Dict[str, Any]


class EventCapture:
    def __init__(self):
        self.events: List[Event] = []
        self.start_time: float = 0
        self.event_id: int = 0
        self.is_recording: bool = False
        self._lock = threading.Lock()
        
        self._keyboard_listener = None
        self._mouse_listener = None
        self._keyboard_controller = KeyboardController()
        self._mouse_controller = MouseController()
        
        self._last_mouse_pos = (0, 0)
        self._sample_interval = config.get("recording.sample_interval", 100)
        self._save_mouse_move = config.get("recording.save_mouse_move", False)
        
        self._on_event_callback: Optional[Callable[[Event], None]] = None
    
    def set_event_callback(self, callback: Callable[[Event], None]):
        self._on_event_callback = callback
    
    def start(self):
        if self.is_recording:
            logger.warning("Already recording")
            return
        
        logger.info("Starting event capture")
        self.events = []
        self.event_id = 0
        self.start_time = time.time()
        self.is_recording = True
        
        self._keyboard_listener = pynput.keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self._mouse_listener = pynput.mouse.Listener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click,
            on_scroll=self._on_mouse_scroll
        )
        
        self._keyboard_listener.start()
        self._mouse_listener.start()
        
        logger.info("Event capture started")
    
    def stop(self):
        if not self.is_recording:
            return
        
        logger.info("Stopping event capture")
        self.is_recording = False
        
        if self._keyboard_listener:
            self._keyboard_listener.stop()
            self._keyboard_listener = None
        
        if self._mouse_listener:
            self._mouse_listener.stop()
            self._mouse_listener = None
        
        logger.info(f"Event capture stopped. Total events: {len(self.events)}")
    
    def _add_event(self, event_type: EventType, data: Dict[str, Any]):
        if not self.is_recording:
            return
        
        timestamp = (time.time() - self.start_time) * 1000
        
        with self._lock:
            event = Event(
                id=self.event_id,
                timestamp=timestamp,
                type=event_type,
                data=data
            )
            self.events.append(event)
            self.event_id += 1
        
        if self._on_event_callback:
            self._on_event_callback(event)
    
    def _on_key_press(self, key):
        try:
            char = key.char if hasattr(key, 'char') else str(key)
        except AttributeError:
            char = str(key)
        
        self._add_event(EventType.KEY_PRESS, {
            "key": char,
            "is_alt": key == Key.alt or key == Key.alt_l or key == Key.alt_r,
            "is_ctrl": key == Key.ctrl or key == Key.ctrl_l or key == Key.ctrl_r,
            "is_shift": key == Key.shift or key == Key.shift_l or key == Key.shift_r,
            "is_win": key == Key.cmd or key == Key.cmd_l or key == Key.cmd_r
        })
    
    def _on_key_release(self, key):
        try:
            char = key.char if hasattr(key, 'char') else str(key)
        except AttributeError:
            char = str(key)
        
        self._add_event(EventType.KEY_RELEASE, {"key": char})
    
    def _on_mouse_move(self, x, y):
        if not self.is_recording:
            return
        
        if not self._save_mouse_move:
            if abs(x - self._last_mouse_pos[0]) < 5 and abs(y - self._last_mouse_pos[1]) < 5:
                return
        
        self._last_mouse_pos = (x, y)
        self._add_event(EventType.MOUSE_MOVE, {"x": x, "y": y})
    
    def _on_mouse_click(self, x, y, button, pressed):
        button_name = str(button).split(".")[-1]
        if pressed:
            self._add_event(EventType.MOUSE_CLICK, {
                "x": x, "y": y, "button": button_name
            })
        else:
            self._add_event(EventType.MOUSE_RELEASE, {
                "x": x, "y": y, "button": button_name
            })
    
    def _on_mouse_scroll(self, x, y, dx, dy):
        self._add_event(EventType.MOUSE_SCROLL, {
            "x": x, "y": y, "dx": dx, "dy": dy
        })
    
    def add_clipboard_event(self, content: str, content_type: str = "text"):
        self._add_event(EventType.CLIPBOARD, {
            "content": content,
            "type": content_type
        })
    
    def add_window_event(self, event_type: EventType, title: str, hwnd: int):
        self._add_event(event_type, {
            "title": title,
            "hwnd": hwnd
        })
    
    def get_events(self) -> List[Event]:
        with self._lock:
            return self.events.copy()
    
    def clear_events(self):
        with self._lock:
            self.events.clear()
            self.event_id = 0
