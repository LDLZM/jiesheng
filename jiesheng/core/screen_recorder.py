import threading
import time
from pathlib import Path
from typing import Optional, Callable, Union
import numpy as np
import cv2
import mss

from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


class ScreenRecorder:
    def __init__(self, output_path: str, fps: int = 10):
        self.output_path = Path(output_path)
        self.fps = fps
        self.is_recording = False
        self._record_thread = None
        self._stop_event = threading.Event()
        
        self._on_frame_callback: Optional[Callable[[np.ndarray], None]] = None
    
    def set_frame_callback(self, callback: Callable[[np.ndarray], None]):
        self._on_frame_callback = callback
    
    def start(self):
        if self.is_recording:
            logger.warning("Already recording")
            return
        
        logger.info(f"Starting screen recording: {self.output_path}")
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.is_recording = True
        self._stop_event.clear()
        self._record_thread = threading.Thread(target=self._record_loop, daemon=True)
        self._record_thread.start()
    
    def stop(self):
        if not self.is_recording:
            return
        
        logger.info("Stopping screen recording")
        self.is_recording = False
        self._stop_event.set()
        
        if self._record_thread:
            self._record_thread.join(timeout=5)
        
        logger.info(f"Screen recording saved to {self.output_path}")
    
    def _record_loop(self):
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            writer = cv2.VideoWriter(
                str(self.output_path),
                fourcc,
                self.fps,
                (monitor["width"], monitor["height"])
            )
            
            frame_interval = 1.0 / self.fps
            last_frame_time = time.time()
            
            while not self._stop_event.is_set():
                start_time = time.time()
                
                img = sct.grab(monitor)
                frame = np.array(img)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
                
                writer.write(frame)
                
                if self._on_frame_callback:
                    self._on_frame_callback(frame)
                
                elapsed = time.time() - start_time
                sleep_time = frame_interval - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)
            
            writer.release()
    
    @staticmethod
    def get_screen_size() -> tuple:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            return (monitor["width"], monitor["height"])
    
    @staticmethod
    def capture_screenshot(output_path: Optional[str] = None) -> Optional[np.ndarray]:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            img = sct.grab(monitor)
            frame = np.array(img)
            frame = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)
            
            if output_path:
                cv2.imwrite(output_path, frame)
                logger.info(f"Screenshot saved to {output_path}")
            
            return frame
