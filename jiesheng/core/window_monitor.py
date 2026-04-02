import threading
import time
from typing import Callable, Optional, List, Dict, Any

from jiesheng.core.event_capture import EventType
from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


class WindowInfo:
    def __init__(self, hwnd: int, title: str, class_name: str = ""):
        self.hwnd = hwnd
        self.title = title
        self.class_name = class_name


class WindowMonitor:
    def __init__(self, event_callback: Optional[Callable[[EventType, str, int], None]] = None):
        self._callback = event_callback
        self._is_running = False
        self._thread = None
        self._last_foreground_hwnd = None
        self._last_foreground_title = ""
    
    def start(self):
        if self._is_running:
            return
        
        logger.info("Starting window monitor")
        self._is_running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
    
    def stop(self):
        self._is_running = False
        if self._thread:
            self._thread.join(timeout=1)
        logger.info("Window monitor stopped")
    
    def set_callback(self, callback: Callable[[EventType, str, int], None]):
        self._callback = callback
    
    def _monitor_loop(self):
        try:
            import win32gui
            import win32console
        except ImportError:
            logger.warning("win32gui not available, window monitoring disabled")
            return
        
        while self._is_running:
            try:
                hwnd = win32gui.GetForegroundWindow()
                if hwnd:
                    title = win32gui.GetWindowText(hwnd)
                    
                    if hwnd != self._last_foreground_hwnd:
                        if self._last_foreground_hwnd and self._callback:
                            self._callback(EventType.WINDOW_FOCUS, self._last_foreground_title, self._last_foreground_hwnd)
                        
                        self._last_foreground_hwnd = hwnd
                        self._last_foreground_title = title
                        
                        if self._callback:
                            self._callback(EventType.WINDOW_FOCUS, title, hwnd)
                
                time.sleep(0.5)
            except Exception as e:
                logger.error(f"Error in window monitor: {e}")
                time.sleep(1)
    
    @staticmethod
    def get_foreground_window() -> Optional[WindowInfo]:
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            if hwnd:
                title = win32gui.GetWindowText(hwnd)
                class_name = win32gui.GetClassName(hwnd) if hwnd else ""
                return WindowInfo(hwnd, title, str(class_name) if class_name else "")
        except Exception as e:
            logger.error(f"Error getting foreground window: {e}")
        return None
    
    @staticmethod
    def get_all_windows() -> List[WindowInfo]:
        windows = []
        
        def enum_callback(hwnd, _):
            try:
                import win32gui
                if win32gui.IsWindowVisible(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if title:
                        class_name = win32gui.GetClassName(hwnd)
                        windows.append(WindowInfo(hwnd, title, str(class_name) if class_name else ""))
            except Exception:
                pass
            return True
        
        try:
            import win32gui
            win32gui.EnumWindows(enum_callback, None)
        except Exception as e:
            logger.error(f"Error enumerating windows: {e}")
        
        return windows
