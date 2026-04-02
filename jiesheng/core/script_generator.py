import os
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from jiesheng.core.event_capture import Event, EventType
from jiesheng.core.serializer import EventSerializer
from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


SCRIPT_TEMPLATE = '''#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
结绳 (JieSheng) - 录制脚本
生成时间: {generated_at}
原始文件: {source_file}
分辨率: {resolution}
事件数: {event_count}
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "jiesheng"))

from jiesheng.core.event_playback import PlaybackEngine
from jiesheng.core.serializer import EventSerializer

{imports}

def run():
    """执行录制的操作"""
    # ===== 元信息 =====
    # 生成时间: {generated_at}
    # 分辨率: {resolution}
    # 事件数: {event_count}

{code}

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="结绳回放脚本")
    parser.add_argument("--speed", type=float, default=1.0, help="回放速度 (默认: 1.0)")
    parser.add_argument("--loop", type=int, default=1, help="循环次数 (默认: 1)")
    args = parser.parse_args()
    
    engine = PlaybackEngine()
    engine.events = load_events()
    engine.speed = args.speed
    engine.loop_count = args.loop
    
    print(f"开始回放: {args.speed}x 速度, {args.loop} 次循环")
    engine.play()
    
    while engine.is_playing:
        import time
        time.sleep(0.1)
    
    print("回放完成!")
'''


def generate_script(events: List[Event], output_path: Path, source_file: Optional[str] = None):
    resolution = EventSerializer.load_metadata_only(source_file)["resolution"] if source_file else {"width": 1920, "height": 1080}
    
    code_lines = []
    imports = []
    
    prev_timestamp = 0
    
    for event in events:
        delay = event.timestamp - prev_timestamp
        if delay > 0:
            code_lines.append(f"    playback.wait({int(delay)})")
        
        if event.type == EventType.MOUSE_MOVE:
            x = event.data.get("x", 0)
            y = event.data.get("y", 0)
            code_lines.append(f"    playback.move_to({x}, {y})")
        
        elif event.type == EventType.MOUSE_CLICK:
            x = event.data.get("x", 0)
            y = event.data.get("y", 0)
            button = event.data.get("button", "left")
            code_lines.append(f"    playback.move_to({x}, {y})")
            code_lines.append(f"    playback.click(button='{button}')")
        
        elif event.type == EventType.MOUSE_RELEASE:
            x = event.data.get("x", 0)
            y = event.data.get("y", 0)
            button = event.data.get("button", "left")
            code_lines.append(f"    playback.move_to({x}, {y})")
            code_lines.append(f"    playback.release(button='{button}')")
        
        elif event.type == EventType.MOUSE_SCROLL:
            dx = event.data.get("dx", 0)
            dy = event.data.get("dy", 0)
            code_lines.append(f"    playback.scroll({dx}, {dy})")
        
        elif event.type == EventType.KEY_PRESS:
            key = event.data.get("key", "")
            if len(key) == 1:
                code_lines.append(f"    playback.type('{key}')")
            else:
                code_lines.append(f"    playback.press_key('{key}')")
        
        elif event.type == EventType.KEY_RELEASE:
            key = event.data.get("key", "")
            code_lines.append(f"    playback.release_key('{key}')")
        
        elif event.type == EventType.CLIPBOARD:
            content = event.data.get("content", "")
            code_lines.append(f"    playback.set_clipboard('''{content}''')")
            code_lines.append(f"    playback.paste()")
        
        elif event.type == EventType.WINDOW_FOCUS:
            title = event.data.get("title", "")
            code_lines.append(f"    playback.focus_window('''{title}''')")
        
        prev_timestamp = event.timestamp
    
    code = "\n".join(code_lines) if code_lines else "    pass"
    
    script_content = SCRIPT_TEMPLATE.format(
        generated_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        source_file=source_file or "N/A",
        resolution=f"{resolution['width']}x{resolution['height']}",
        event_count=len(events),
        imports="\n".join(imports) if imports else "",
        code=code
    )
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(script_content)
    
    logger.info(f"Generated script: {output_path}")
    return output_path


def generate_playback_module() -> str:
    return '''"""结绳回放模块"""
import time
import threading
from typing import List

from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Controller as KeyboardController

from jiesheng.core.event_capture import Event, EventType


class PlaybackHelper:
    def __init__(self):
        self.mouse = MouseController()
        self.keyboard = KeyboardController()
        self.events: List[Event] = []
    
    def wait(self, ms: int):
        """等待指定毫秒"""
        time.sleep(ms / 1000)
    
    def move_to(self, x: int, y: int):
        """移动鼠标到指定位置"""
        self.mouse.position = (x, y)
    
    def click(self, button: str = "left"):
        """鼠标点击"""
        btn = Button.left if button == "left" else Button.right if button == "right" else Button.middle
        self.mouse.press(btn)
        self.mouse.release(btn)
    
    def press(self, button: str = "left"):
        """鼠标按下"""
        btn = Button.left if button == "left" else Button.right if button == "right" else Button.middle
        self.mouse.press(btn)
    
    def release(self, button: str = "left"):
        """鼠标释放"""
        btn = Button.left if button == "left" else Button.right if button == "right" else Button.middle
        self.mouse.release(btn)
    
    def scroll(self, dx: int, dy: int):
        """鼠标滚轮"""
        self.mouse.scroll(dx, dy)
    
    def type(self, text: str):
        """输入文本"""
        self.keyboard.type(text)
    
    def press_key(self, key: str):
        """按下按键"""
        from pynput.keyboard import Key
        key_map = {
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
        }
        if key in key_map:
            self.keyboard.press(key_map[key])
        else:
            self.keyboard.press(key)
    
    def release_key(self, key: str):
        """释放按键"""
        from pynput.keyboard import Key
        key_map = {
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
        }
        if key in key_map:
            self.keyboard.release(key_map[key])
        else:
            self.keyboard.release(key)
    
    def set_clipboard(self, text: str):
        """设置剪贴板"""
        from jiesheng.core.clipboard_monitor import ClipboardMonitor
        ClipboardMonitor.set_text(text)
    
    def paste(self):
        """粘贴"""
        import win32api
        import win32con
        win32api.keybd_event(win32con.VK_CONTROL, 0, 0, 0)
        win32api.keybd_event(ord('V'), 0, 0, 0)
        win32api.keybd_event(ord('V'), 0, win32con.KEYEVENTF_KEYUP, 0)
        win32api.keybd_event(win32con.VK_CONTROL, 0, win32con.KEYEVENTF_KEYUP, 0)
    
    def focus_window(self, title: str):
        """聚焦窗口"""
        import win32gui
        import win32con
        
        def find_window_callback(hwnd, _):
            if win32gui.IsWindowVisible(hwnd):
                window_title = win32gui.GetWindowText(hwnd)
                if title in window_title:
                    win32gui.SetForegroundWindow(hwnd)
                    return False
            return True
        
        win32gui.EnumWindows(find_window_callback, None)


# 全局实例
playback = PlaybackHelper()


def load_events():
    """加载事件 (由生成脚本调用)"""
    from jiesheng.core.event_capture import Event, EventType
    from jiesheng.core.serializer import EventSerializer
    from pathlib import Path
    
    # 这里会由生成脚本填充
    events = []
    return events


def execute(func, speed: float = 1.0, loop: int = 1):
    """执行回放"""
    from jiesheng.core.event_playback import PlaybackEngine
    
    engine = PlaybackEngine()
    engine.events = func()
    engine.speed = speed
    engine.loop_count = loop
    engine.play()
    
    while engine.is_playing:
        time.sleep(0.1)
'''
