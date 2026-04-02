from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPainter, QColor, QLinearGradient

class KeyboardVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(180)
        self.setStyleSheet("background-color: #1a1a1a; border-radius: 8px;")
        self.pressed_keys = set()
        
        self.keyboard_layout = [
            ["Esc", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12"],
            ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "Backspace"],
            ["Tab", "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "[", "]", "\\"],
            ["Caps", "A", "S", "D", "F", "G", "H", "J", "K", "L", ";", "'", "Enter"],
            ["Shift", "Z", "X", "C", "V", "B", "N", "M", ",", ".", "/", "Shift"],
            ["Ctrl", "Win", "Alt", "Space", "Alt", "Win", "Ctrl"],
        ]
        
        self.key_widths = {
            "Esc": 30, "F1": 30, "F2": 30, "F3": 30, "F4": 30, "F5": 30, "F6": 30,
            "F7": 30, "F8": 30, "F9": 30, "F10": 30, "F11": 30, "F12": 30,
            "`": 30, "1": 30, "2": 30, "3": 30, "4": 30, "5": 30, "6": 30, "7": 30,
            "8": 30, "9": 30, "0": 30, "-": 30, "=": 30, "Backspace": 60,
            "Tab": 40, "Q": 30, "W": 30, "E": 30, "R": 30, "T": 30, "Y": 30,
            "U": 30, "I": 30, "O": 30, "P": 30, "[": 30, "]": 30, "\\": 40,
            "Caps": 50, "A": 30, "S": 30, "D": 30, "F": 30, "G": 30, "H": 30,
            "J": 30, "K": 30, "L": 30, ";": 30, "'": 30, "Enter": 60,
            "Shift": 50, "Z": 30, "X": 30, "C": 30, "V": 30, "B": 30, "N": 30,
            "M": 30, ",": 30, ".": 30, "/": 30, "Shift": 70,
            "Ctrl": 40, "Win": 35, "Alt": 35, "Space": 150, "Alt": 35, "Win": 35, "Ctrl": 40,
        }
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        margin = 10
        available_width = width - margin * 2
        
        total_keys = sum(self.key_widths.get(k, 30) for row in self.keyboard_layout for k in row)
        total_gaps = len(sum(self.keyboard_layout, [])) - 1
        scale = available_width / (total_keys + total_gaps * 3)
        
        y = 8
        for row in self.keyboard_layout:
            x = margin
            for key in row:
                w = max(20, int(self.key_widths.get(key, 30) * scale))
                h = 22
                
                is_pressed = key in self.pressed_keys or key.lower() in self.pressed_keys
                
                if is_pressed:
                    painter.setBrush(QColor("#4CAF50"))
                    painter.setPen(QColor("#388E3C"))
                else:
                    painter.setBrush(QColor("#333333"))
                    painter.setPen(QColor("#555555"))
                
                painter.drawRoundedRect(x, y, w - 2, h - 2, 3, 3)
                
                if is_pressed or w > 25:
                    painter.setPen(QColor("white") if is_pressed else QColor("#888888"))
                    painter.setFont(QFont("Microsoft YaHei", 7))
                    painter.drawText(x, y, w, h, Qt.AlignCenter, key)
                
                x += w + 3
            
            y += h + 3
    
    def show_key(self, key):
        self.pressed_keys.add(key)
        self.update()
    
    def hide_key(self, key):
        self.pressed_keys.discard(key)
        self.update()
    
    def clear(self):
        self.pressed_keys.clear()
        self.update()


class MouseVisualizer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(120)
        self.setStyleSheet("background-color: #1a1a1a; border-radius: 8px;")
        self.mouse_pos = (100, 60)
        self.click_positions = []
        self.drag_positions = []
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        painter.setBrush(QColor("#252525"))
        painter.setPen(QColor("#444444"))
        painter.drawRoundedRect(5, 5, width - 10, height - 10, 8, 8)
        
        for pos in self.click_positions:
            px = int(pos[0] / 1920 * (width - 20)) + 10
            py = int(pos[1] / 1080 * (height - 20)) + 10
            painter.setBrush(QColor("#FF5722"))
            painter.setPen(QColor("#FF5722"))
            painter.drawEllipse(px - 8, py - 8, 16, 16)
        
        if len(self.drag_positions) > 1:
            painter.setPen(QColor("#4CAF50"))
            for i in range(len(self.drag_positions) - 1):
                p1x = int(self.drag_positions[i][0] / 1920 * (width - 20)) + 10
                p1y = int(self.drag_positions[i][1] / 1080 * (height - 20)) + 10
                p2x = int(self.drag_positions[i + 1][0] / 1920 * (width - 20)) + 10
                p2y = int(self.drag_positions[i + 1][1] / 1080 * (height - 20)) + 10
                painter.drawLine(p1x, p1y, p2x, p2y)
        
        mx = int(self.mouse_pos[0] / 1920 * (width - 20)) + 10
        my = int(self.mouse_pos[1] / 1080 * (height - 20)) + 10
        
        painter.setBrush(QColor("#2196F3"))
        painter.setPen(QColor("#1976D2"))
        painter.drawEllipse(mx - 12, my - 12, 24, 24)
        
        painter.setBrush(QColor("#1565C0"))
        painter.drawEllipse(mx - 6, my - 6, 12, 12)
        
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Microsoft YaHei", 7))
        painter.drawText(mx - 20, my + 25, 40, 15, Qt.AlignCenter, 
                        f"{self.mouse_pos[0]},{self.mouse_pos[1]}")
    
    def set_position(self, x, y):
        self.mouse_pos = (x, y)
        self.drag_positions.append((x, y))
        if len(self.drag_positions) > 30:
            self.drag_positions = self.drag_positions[-20:]
        self.update()
    
    def add_click(self, x, y, button):
        self.click_positions.append((x, y))
        if len(self.click_positions) > 5:
            self.click_positions = self.click_positions[-3:]
        self.mouse_pos = (x, y)
        self.drag_positions.append((x, y))
        self.update()
    
    def clear(self):
        self.mouse_pos = (100, 60)
        self.click_positions.clear()
        self.drag_positions.clear()
        self.update()


class PreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(2)
        
        keyboard_label = QLabel("⌨ 键盘")
        keyboard_label.setStyleSheet("font-size: 10px; color: #888; margin: 2px;")
        layout.addWidget(keyboard_label)
        
        self.keyboard_viz = KeyboardVisualizer()
        layout.addWidget(self.keyboard_viz)
        
        mouse_label = QLabel("🖱 鼠标")
        mouse_label.setStyleSheet("font-size: 10px; color: #888; margin: 2px;")
        layout.addWidget(mouse_label)
        
        self.mouse_viz = MouseVisualizer()
        layout.addWidget(self.mouse_viz)
    
    def show_key(self, key):
        self.keyboard_viz.show_key(key)
    
    def hide_key(self, key):
        self.keyboard_viz.hide_key(key)
    
    def set_mouse_position(self, x, y):
        self.mouse_viz.set_position(x, y)
    
    def add_mouse_click(self, x, y, button=""):
        self.mouse_viz.add_click(x, y, button)
    
    def clear(self):
        self.keyboard_viz.clear()
        self.mouse_viz.clear()
