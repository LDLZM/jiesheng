import time
import threading
from typing import List, Optional, Callable, Union
from dataclasses import dataclass

import pynput
from pynput.mouse import Button
from pynput.keyboard import Key

from jiesheng.core.event_capture import Event, EventType
from jiesheng.core.serializer import EventSerializer, get_screen_resolution
from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


class PlaybackEngine:
    def __init__(self, record_file: Optional[str] = None):
        self.events: List[Event] = []
        self.current_resolution = get_screen_resolution()
        self.recorded_resolution = None
        
        self.is_playing = False
        self.is_paused = False
        self.is_stopped = True
        
        self.speed = 1.0
        self.loop_count = 1
        self.current_loop = 0
        
        self._playback_thread = None
        self._stop_event = threading.Event()
        self._pause_event = threading.Event()
        
        self._on_progress_callback: Optional[Callable[[int, int, Optional[Event]], None]] = None
        self._on_complete_callback: Optional[Callable[[], None]] = None
        
        if record_file:
            self.load(record_file)
    
    def set_progress_callback(self, callback: Callable[[int, int], None]):
        self._on_progress_callback = callback
    
    def set_complete_callback(self, callback: Callable[[], None]):
        self._on_complete_callback = callback
    
    def load(self, record_file: Union[str, str]):
        data = EventSerializer.load(record_file)
        self.events = data["events"]
        self.events = [e for e in self.events 
                       if e.data.get("key") not in ("RecordingStart", "RecordingEnd")]
        self.recorded_resolution = data["metadata"]["resolution"]
        logger.info(f"Loaded {len(self.events)} events from {record_file}")
    
    def play(self, speed: float = 1.0, loop: int = 1):
        if not self.events:
            logger.warning("No events to play")
            return
        
        if self.is_playing and not self.is_paused:
            logger.warning("Already playing")
            return
        
        self.speed = speed
        self.loop_count = loop
        self.is_playing = True
        self.is_paused = False
        self.is_stopped = False
        self._stop_event.clear()
        self._pause_event.clear()
        
        self._playback_thread = threading.Thread(target=self._playback_loop, daemon=True)
        self._playback_thread.start()
        
        logger.info(f"Starting playback: speed={speed}x, loop={loop}")
    
    def pause(self):
        if self.is_playing and not self.is_paused:
            self.is_paused = True
            self._pause_event.set()
            logger.info("Playback paused")
    
    def resume(self):
        if self.is_playing and self.is_paused:
            self.is_paused = False
            self._pause_event.clear()
            logger.info("Playback resumed")
    
    def stop(self):
        self.is_playing = False
        self.is_paused = False
        self.is_stopped = True
        self._stop_event.set()
        
        if self._playback_thread and self._playback_thread.is_alive():
            self._playback_thread.join(timeout=1)
        
        logger.info("Playback stopped")
    
    def _playback_loop(self):
        from pynput.mouse import Controller as MouseController
        from pynput.keyboard import Controller as KeyboardController
        
        mouse = MouseController()
        keyboard = KeyboardController()
        
        pressed_keys = set()
        
        self.current_loop = 0
        
        while self.current_loop < self.loop_count and not self._stop_event.is_set():
            self.current_loop += 1
            logger.info(f"Starting loop {self.current_loop}/{self.loop_count}")
            
            for i, event in enumerate(self.events):
                if self._stop_event.is_set():
                    break
                
                while self.is_paused and not self._stop_event.is_set():
                    self._pause_event.wait()
                
                if self._stop_event.is_set():
                    break
                
                key = event.data.get("key", "")
                if key in ("RecordingStart", "RecordingEnd"):
                    continue
                
                if event.type == EventType.KEY_RELEASE:
                    key = event.data.get("key", "")
                    if key in pressed_keys:
                        pressed_keys.discard(key)
                
                self._play_event(event, mouse, keyboard)
                
                if event.type == EventType.KEY_PRESS:
                    key = event.data.get("key", "")
                    pressed_keys.add(key)
                
                if self._on_progress_callback:
                    self._on_progress_callback(i + 1, len(self.events), event)
                
                if i < len(self.events) - 1:
                    next_event = self.events[i + 1]
                    delay = (next_event.timestamp - event.timestamp) / self.speed
                    if delay > 0:
                        time.sleep(delay / 1000)
            
            for key in list(pressed_keys):
                try:
                    k = self._get_key(key)
                    if k:
                        keyboard.release(k)
                except:
                    pass
            pressed_keys.clear()
        
        self.is_playing = False
        if self._on_complete_callback:
            self._on_complete_callback()
        
        logger.info("Playback completed")
    
    def _play_event(self, event: Event, mouse, keyboard):
        from pynput.keyboard import Key
        
        x, y = self._adapt_position(event.data.get("x", 0), event.data.get("y", 0))
        
        if event.type == EventType.MOUSE_MOVE:
            mouse.position = (x, y)
        
        elif event.type == EventType.MOUSE_CLICK:
            mouse.position = (x, y)
            button = self._get_mouse_button(event.data.get("button", "left"))
            mouse.press(button)
        
        elif event.type == EventType.MOUSE_RELEASE:
            mouse.position = (x, y)
            button = self._get_mouse_button(event.data.get("button", "left"))
            mouse.release(button)
        
        elif event.type == EventType.MOUSE_SCROLL:
            mouse.position = (x, y)
            mouse.scroll(event.data.get("dx", 0), event.data.get("dy", 0))
        
        elif event.type == EventType.KEY_PRESS:
            key = self._get_key(event.data.get("key", ""))
            if key:
                keyboard.press(key)
        
        elif event.type == EventType.KEY_RELEASE:
            key = self._get_key(event.data.get("key", ""))
            if key:
                keyboard.release(key)
    
    def _adapt_position(self, x: int, y: int) -> tuple:
        if not self.recorded_resolution:
            return (x, y)
        
        scale_x = self.current_resolution["width"] / self.recorded_resolution["width"]
        scale_y = self.current_resolution["height"] / self.recorded_resolution["height"]
        
        return (
            int(x * scale_x),
            int(y * scale_y)
        )
    
    def _get_mouse_button(self, button_name: str) -> Button:
        button_name = button_name.lower()
        if button_name == "left":
            return Button.left
        elif button_name == "right":
            return Button.right
        elif button_name == "middle":
            return Button.middle
        return Button.left
    
    def _get_key(self, key_str: str):
        from pynput.keyboard import Key
        
        key_map = {
            "Key.alt": Key.alt,
            "Key.alt_l": Key.alt_l,
            "Key.alt_r": Key.alt_r,
            "Key.ctrl": Key.ctrl,
            "Key.ctrl_l": Key.ctrl_l,
            "Key.ctrl_r": Key.ctrl_r,
            "Key.shift": Key.shift,
            "Key.shift_l": Key.shift_l,
            "Key.shift_r": Key.shift_r,
            "Key.cmd": Key.cmd,
            "Key.cmd_l": Key.cmd_l,
            "Key.cmd_r": Key.cmd_r,
            "Key.enter": Key.enter,
            "Key.esc": Key.esc,
            "Key.space": Key.space,
            "Key.tab": Key.tab,
            "Key.backspace": Key.backspace,
            "Key.delete": Key.delete,
            "Key.up": Key.up,
            "Key.down": Key.down,
            "Key.left": Key.left,
            "Key.right": Key.right,
            "Key.f1": Key.f1,
            "Key.f2": Key.f2,
            "Key.f3": Key.f3,
            "Key.f4": Key.f4,
            "Key.f5": Key.f5,
            "Key.f6": Key.f6,
            "Key.f7": Key.f7,
            "Key.f8": Key.f8,
            "Key.f9": Key.f9,
            "Key.f10": Key.f10,
            "Key.f11": Key.f11,
            "Key.f12": Key.f12,
        }
        
        if key_str in key_map:
            return key_map[key_str]
        
        if len(key_str) == 1:
            return key_str
        
        return key_str
