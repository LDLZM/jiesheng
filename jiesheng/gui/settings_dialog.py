from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QGroupBox, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt, pyqtSignal

from jiesheng.utils.config import config

class ShortcutRecorder(QLineEdit):
    shortcut_changed = pyqtSignal(str)
    
    def __init__(self, action_name, parent=None):
        super().__init__(parent)
        self.action_name = action_name
        self.setReadOnly(True)
        self.setPlaceholderText("点击并按下快捷键...")
        self._current_key = ""
        
    def keyPressEvent(self, event):
        key = event.key()
        if key == Qt.Key_Escape:
            self.setText("")
            self._current_key = ""
            return
        
        modifiers = event.modifiers()
        key_list = []
        
        if modifiers & Qt.ControlModifier:
            key_list.append("Ctrl")
        if modifiers & Qt.ShiftModifier:
            key_list.append("Shift")
        if modifiers & Qt.AltModifier:
            key_list.append("Alt")
        
        key_name = self._get_key_name(key)
        if key_name:
            key_list.append(key_name)
        
        if key_list:
            self._current_key = "+".join(key_list)
            self.setText(self._current_key)
            self.shortcut_changed.emit(self._current_key)
    
    def _get_key_name(self, key):
        key_map = {
            Qt.Key_F1: "F1", Qt.Key_F2: "F2", Qt.Key_F3: "F3", Qt.Key_F4: "F4",
            Qt.Key_F5: "F5", Qt.Key_F6: "F6", Qt.Key_F7: "F7", Qt.Key_F8: "F8",
            Qt.Key_F9: "F9", Qt.Key_F10: "F10", Qt.Key_F11: "F11", Qt.Key_F12: "F12",
            Qt.Key_Space: "Space", Qt.Key_Enter: "Enter", Qt.Key_Return: "Return",
            Qt.Key_Tab: "Tab", Qt.Key_Backspace: "Backspace", Qt.Key_Delete: "Delete",
            Qt.Key_Escape: "Escape",
            Qt.Key_Up: "Up", Qt.Key_Down: "Down", Qt.Key_Left: "Left", Qt.Key_Right: "Right",
        }
        if key in key_map:
            return key_map[key]
        if key >= Qt.Key_A and key <= Qt.Key_Z:
            return chr(key)
        if key >= Qt.Key_0 and key <= Qt.Key_9:
            return chr(key)
        return None
    
    def get_shortcut(self):
        return self._current_key


class SettingsDialog(QDialog):
    shortcuts_saved = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setMinimumSize(450, 450)
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        path_group = QGroupBox("存储路径设置")
        path_layout = QVBoxLayout()
        
        path_label = QLabel("录制文件保存位置:")
        path_layout.addWidget(path_label)
        
        path_row = QHBoxLayout()
        self.path_input = QLineEdit()
        self.path_input.setReadOnly(True)
        self.btn_browse = QPushButton("浏览...")
        self.btn_browse.clicked.connect(self.browse_path)
        
        path_row.addWidget(self.path_input)
        path_row.addWidget(self.btn_browse)
        path_layout.addLayout(path_row)
        
        path_group.setLayout(path_layout)
        layout.addWidget(path_group)
        
        shortcuts_group = QGroupBox("快捷键设置")
        shortcuts_layout = QVBoxLayout()
        
        self.shortcut_widgets = {}
        
        actions = [
            ("start_recording", "开始录制"),
            ("stop_recording", "停止录制"),
            ("start_playback", "开始播放"),
            ("export_script", "导出脚本"),
            ("stop_playback", "停止播放"),
        ]
        
        for action_key, action_name in actions:
            row = QHBoxLayout()
            label = QLabel(action_name)
            label.setMinimumWidth(100)
            
            recorder = ShortcutRecorder(action_key)
            recorder.shortcut_changed.connect(lambda k, a=action_key: self.on_shortcut_changed(a, k))
            
            self.shortcut_widgets[action_key] = recorder
            
            row.addWidget(label)
            row.addWidget(recorder)
            shortcuts_layout.addLayout(row)
        
        shortcuts_group.setLayout(shortcuts_layout)
        layout.addWidget(shortcuts_group)
        
        info_label = QLabel("提示: 按住 Ctrl/Shift/Alt + 功能键设置组合键\n按 Escape 清除快捷键")
        info_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(info_label)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("保存")
        btn_save.clicked.connect(self.save_settings)
        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        
        buttons.addStretch()
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        layout.addLayout(buttons)
    
    def browse_path(self):
        directory = QFileDialog.getExistingDirectory(
            self,
            "选择保存目录",
            self.path_input.text() or "."
        )
        if directory:
            self.path_input.setText(directory)
    
    def load_settings(self):
        recording_path = config.get("recording.path", "")
        if recording_path:
            self.path_input.setText(recording_path)
        else:
            from pathlib import Path
            self.path_input.setText(str(Path.home() / "jiesheng" / "recordings"))
        
        for action_key, widget in self.shortcut_widgets.items():
            shortcut = config.get_shortcut(action_key)
            widget.setText(shortcut)
    
    def on_shortcut_changed(self, action, key):
        pass
    
    def save_settings(self):
        path = self.path_input.text().strip()
        if path:
            import os
            if not os.path.isdir(path):
                QMessageBox.warning(self, "错误", "请选择有效的目录路径")
                return
            config.set("recording.path", path)
        
        for action_key, widget in self.shortcut_widgets.items():
            key = widget.get_shortcut()
            if key:
                config.set_shortcut(action_key, key)
        
        config.save()
        
        QMessageBox.information(self, "保存成功", "设置已保存，重启后生效")
        self.accept()
