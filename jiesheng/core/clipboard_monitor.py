import threading
import time
from typing import Optional, Callable
from io import BytesIO

from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


class ClipboardMonitor:
    def __init__(self, event_callback: Optional[Callable[[str, str], None]] = None):
        self._callback = event_callback
        self._is_running = False
        self._thread = None
        self._last_text = None
        self._last_image_hash = None
    
    def start(self):
        if self._is_running:
            return
        
        logger.info("Starting clipboard monitor")
        self._is_running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
    
    def stop(self):
        self._is_running = False
        if self._thread:
            self._thread.join(timeout=1)
        logger.info("Clipboard monitor stopped")
    
    def set_callback(self, callback: Callable[[str, str], None]):
        self._callback = callback
    
    def _monitor_loop(self):
        try:
            import win32clipboard
        except ImportError:
            logger.warning("win32clipboard not available, clipboard monitoring disabled")
            return
        
        while self._is_running:
            try:
                if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                    win32clipboard.OpenClipboard()
                    try:
                        text = win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                        if text and text != self._last_text:
                            self._last_text = text
                            if self._callback:
                                self._callback(text, "text")
                    except Exception:
                        pass
                    finally:
                        win32clipboard.CloseClipboard()
                
                time.sleep(0.3)
            except Exception as e:
                logger.error(f"Error in clipboard monitor: {e}")
                time.sleep(1)
    
    @staticmethod
    def get_current_text() -> Optional[str]:
        try:
            import win32clipboard
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_UNICODETEXT):
                win32clipboard.OpenClipboard()
                try:
                    return win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
                finally:
                    win32clipboard.CloseClipboard()
        except Exception as e:
            logger.error(f"Error getting clipboard text: {e}")
        return None
    
    @staticmethod
    def set_text(text: str):
        try:
            import win32clipboard
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_UNICODETEXT, text)
            win32clipboard.CloseClipboard()
            logger.info("Text copied to clipboard")
        except Exception as e:
            logger.error(f"Error setting clipboard text: {e}")
    
    @staticmethod
    def get_current_image() -> Optional[bytes]:
        try:
            import win32clipboard
            if win32clipboard.IsClipboardFormatAvailable(win32clipboard.CF_BITMAP):
                win32clipboard.OpenClipboard()
                try:
                    return win32clipboard.GetClipboardData(win32clipboard.CF_BITMAP)
                finally:
                    win32clipboard.CloseClipboard()
        except Exception as e:
            logger.error(f"Error getting clipboard image: {e}")
        return None
