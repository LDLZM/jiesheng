import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem, QTextEdit, QLabel, QPushButton, QMessageBox, QAction, QToolBar, QShortcut, QInputDialog, QLineEdit, QMenu
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QIcon, QFont

from jiesheng.core import EventCapture, EventSerializer, PlaybackEngine, ScreenRecorder
from jiesheng.core.scheduler import TaskScheduler
from jiesheng.utils.logger import get_logger
from jiesheng.utils.config import config
from jiesheng.core.script_generator import generate_script

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.event_capture = EventCapture()
        self.playback_engine = PlaybackEngine()
        self.screen_recorder = None
        self.task_scheduler = TaskScheduler()
        
        self.is_recording = False
        self.is_playing = False
        self.current_file = None
        self.recording_start_time = 0
        self.recorded_events = []
        
        self.update_recordings_dir()
        
        self.init_ui()
        self.setup_connections()
        self.load_recordings()
        self.task_scheduler.start()
    
    def update_recordings_dir(self):
        custom_path = config.get("recording.path", "")
        if custom_path:
            self.recordings_dir = Path(custom_path)
        else:
            self.recordings_dir = Path(__file__).parent.parent.parent / "recordings"
        self.recordings_dir.mkdir(exist_ok=True)
    
    def init_ui(self):
        self.setWindowTitle("结绳 (JieSheng) - Windows操作录制与回放工具")
        self.resize(1000, 700)
        self.setMinimumSize(800, 600)
        
        self.setup_toolbar()
        self.setup_central_widget()
        self.setup_statusbar()
        
        self._update_resolution_label()
    
    def setup_toolbar(self):
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)
        
        self.btn_record = QPushButton("🎙 录制 (F9)")
        self.btn_record.setFixedSize(120, 40)
        self.btn_record.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; border-radius: 5px;")
        
        self.btn_stop = QPushButton("⏹ 停止 (Ctrl+Q)")
        self.btn_stop.setFixedSize(120, 40)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setStyleSheet("background-color: #f44336; color: white; font-weight: bold; border-radius: 5px;")
        
        self.btn_play = QPushButton("▶ 播放 (F10)")
        self.btn_play.setFixedSize(120, 40)
        self.btn_play.setEnabled(False)
        
        self.btn_task = QPushButton("⏰ 定时任务")
        self.btn_task.setFixedSize(100, 40)
        
        self.btn_settings = QPushButton("⚙ 设置")
        self.btn_settings.setFixedSize(80, 40)
        
        toolbar.addWidget(self.btn_record)
        toolbar.addWidget(self.btn_stop)
        toolbar.addWidget(self.btn_play)
        toolbar.addSeparator()
        toolbar.addWidget(self.btn_task)
        toolbar.addWidget(self.btn_settings)
        toolbar.addWidget(QLabel("  "))
    
    def setup_central_widget(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        
        content_widget = QWidget()
        content_layout = QHBoxLayout(content_widget)
        
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        list_label = QLabel("📁 录制列表")
        list_label.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        left_layout.addWidget(list_label)
        
        self.list_recordings = QListWidget()
        self.list_recordings.setMinimumWidth(250)
        self.list_recordings.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_recordings.customContextMenuRequested.connect(self.show_list_context_menu)
        left_layout.addWidget(self.list_recordings)
        
        self.btn_export_script = QPushButton("📜 导出脚本")
        self.btn_export_script.setEnabled(False)
        left_layout.addWidget(self.btn_export_script)
        
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        preview_label = QLabel("🎮 实时预览")
        preview_label.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        right_layout.addWidget(preview_label)
        
        from jiesheng.gui.preview_panel import PreviewPanel
        self.preview_panel = PreviewPanel()
        right_layout.addWidget(self.preview_panel)
        
        content_layout.addWidget(left_panel, 1)
        content_layout.addWidget(right_panel, 2)
        
        main_layout.addWidget(content_widget)
    
    def setup_statusbar(self):
        self.statusBar().showMessage("就绪")
        
        status_widget = QWidget()
        status_layout = QHBoxLayout(status_widget)
        status_layout.setContentsMargins(0, 0, 0, 0)
        
        self.label_event_count = QLabel("事件: 0")
        self.label_duration = QLabel("时长: 00:00")
        self.label_resolution = QLabel("分辨率: -")
        self.label_status = QLabel("● 待命")
        self.label_status.setStyleSheet("color: #4CAF50; font-weight: bold;")
        
        status_layout.addWidget(self.label_event_count)
        status_layout.addWidget(self.label_resolution)
        status_layout.addStretch()
        status_layout.addWidget(self.label_duration)
        status_layout.addWidget(self.label_status)
        
        self.statusBar().addPermanentWidget(status_widget)
    
    def setup_connections(self):
        self.btn_record.clicked.connect(self.start_recording)
        self.btn_stop.clicked.connect(self.stop_recording)
        self.btn_play.clicked.connect(self.start_playback)
        self.btn_task.clicked.connect(self.show_task_dialog)
        self.btn_settings.clicked.connect(self.show_settings)
        self.btn_export_script.clicked.connect(self.export_script)
        
        self.list_recordings.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.list_recordings.customContextMenuRequested.connect(self.show_list_context_menu)
        
        self.event_capture.set_event_callback(self.on_new_event)
        
        self.playback_engine.set_progress_callback(self.on_playback_progress)
        self.playback_engine.set_complete_callback(self.on_playback_complete)
        
        self.setup_shortcuts()
    
    def show_list_context_menu(self, position):
        item = self.list_recordings.itemAt(position)
        if not item:
            return
        
        menu = QMenu(self)
        
        rename_action = menu.addAction("重命名")
        delete_action = menu.addAction("删除")
        
        action = menu.exec_(self.list_recordings.mapToGlobal(position))
        
        if action == rename_action:
            self.rename_recording(item)
        elif action == delete_action:
            self.delete_recording(item)
    
    def rename_recording(self, item):
        old_filepath = Path(item.data(Qt.UserRole))
        old_name = old_filepath.stem
        
        new_name, ok = QInputDialog.getText(
            self,
            "重命名",
            "请输入新文件名:",
            QLineEdit.Normal,
            old_name
        )
        
        if not ok or not new_name.strip() or new_name == old_name:
            return
        
        new_name = new_name.strip().replace("/", "_").replace("\\", "_").replace(":", "_")
        if not new_name.endswith(".json"):
            new_name += ".json"
        
        new_filepath = self.recordings_dir / new_name
        
        if new_filepath.exists():
            QMessageBox.warning(self, "错误", "文件名已存在")
            return
        
        old_filepath.rename(new_filepath)
        
        old_script = Path(__file__).parent.parent.parent / "scripts" / f"{old_filepath.stem}.py"
        new_script = Path(__file__).parent.parent.parent / "scripts" / f"{new_filepath.stem}.py"
        if old_script.exists():
            old_script.rename(new_script)
        
        item.setText(f"📁 {new_filepath.stem}")
        item.setData(Qt.UserRole, str(new_filepath))
        
        if self.current_file == str(old_filepath):
            self.current_file = str(new_filepath)
        
        self.statusBar().showMessage(f"已重命名为: {new_filepath.stem}")
    
    def delete_recording(self, item):
        reply = QMessageBox.question(
            self,
            "确认删除",
            "确定要删除这个录制文件吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        filepath = Path(item.data(Qt.UserRole))
        
        script_file = Path(__file__).parent.parent.parent / "scripts" / f"{filepath.stem}.py"
        
        if filepath.exists():
            filepath.unlink()
        if script_file.exists():
            script_file.unlink()
        
        if self.current_file == str(filepath):
            self.current_file = None
            self.btn_play.setEnabled(False)
            self.btn_export_script.setEnabled(False)
        
        row = self.list_recordings.row(item)
        self.list_recordings.takeItem(row)
        
        self.statusBar().showMessage("已删除")
    
    def setup_shortcuts(self):
        from PyQt5.QtWidgets import QShortcut
        from PyQt5.QtGui import QKeySequence
        
        shortcuts_map = {
            config.get_shortcut("start_recording"): self.start_recording,
            config.get_shortcut("stop_recording"): self.stop_recording,
            config.get_shortcut("start_playback"): self.start_playback,
            config.get_shortcut("export_script"): self.export_script,
            config.get_shortcut("stop_playback"): self.stop_playback,
        }
        
        for key, callback in shortcuts_map.items():
            if key:
                shortcut = QShortcut(QKeySequence(key), self)
                shortcut.activated.connect(callback)
    
    def load_recordings(self):
        self.list_recordings.clear()
        
        for file in sorted(self.recordings_dir.glob("*.json")):
            item = QListWidgetItem(f"📁 {file.stem}")
            item.setData(Qt.UserRole, str(file))
            self.list_recordings.addItem(item)
    
    def start_recording(self):
        import time
        self.recorded_events = []
        self.recording_start_time = time.time()
        
        from jiesheng.core.event_capture import Event, EventType
        start_event = Event(
            id=0,
            timestamp=0,
            type=EventType.KEY_PRESS,
            data={"key": "RecordingStart", "description": "开始录制"}
        )
        self.recorded_events.append(start_event)
        
        self.event_capture.start()
        self.is_recording = True
        
        self.btn_record.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_play.setEnabled(False)
        self.label_status.setText("🔴 录制中")
        self.label_status.setStyleSheet("color: #f44336; font-weight: bold;")
        self.statusBar().showMessage("正在录制... (F9开始, Ctrl+Q停止)")
        self.preview_panel.clear()
        
        self._timer = QTimer()
        self._timer.timeout.connect(self.update_duration)
        self._timer.start(100)
        
        logger.info("Recording started")
    
    def stop_recording(self):
        from jiesheng.core.event_capture import Event, EventType
        import time
        
        end_timestamp = (time.time() - self.recording_start_time) * 1000
        end_event = Event(
            id=999999,
            timestamp=end_timestamp,
            type=EventType.KEY_PRESS,
            data={"key": "RecordingEnd", "description": "结束录制"}
        )
        
        self.event_capture.stop()
        self.is_recording = False
        
        self._timer.stop()
        
        self.btn_record.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_play.setEnabled(True)
        self.label_status.setText("● 待命")
        self.label_status.setStyleSheet("color: #4CAF50; font-weight: bold;")
        self.statusBar().showMessage("录制完成")
        
        self.recorded_events = self.event_capture.get_events()
        self.recorded_events = [e for e in self.recorded_events 
                                if e.data.get("key") not in ("RecordingStart", "RecordingEnd")]
        logger.info(f"Recording stopped. Total events: {len(self.recorded_events)}")
        
        self.save_recording()
        self.preview_panel.clear()
    
    def save_recording(self, show_dialog=True):
        if not self.recorded_events:
            return
        
        from datetime import datetime
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_name = f"recording_{timestamp}"
        
        if show_dialog:
            name, ok = QInputDialog.getText(
                self, 
                "保存录制", 
                "请输入文件名:",
                QLineEdit.Normal,
                default_name
            )
            
            if not ok or not name.strip():
                return
            
            filename = name.strip().replace("/", "_").replace("\\", "_").replace(":", "_")
            if not filename.endswith(".json"):
                filename += ".json"
            
            filepath = self.recordings_dir / filename
            
            if filepath.exists():
                QMessageBox.warning(self, "文件已存在", "文件名已存在，请使用其他名称")
                return
        else:
            filename = default_name + ".json"
            filepath = self.recordings_dir / filename
            
            counter = 1
            while filepath.exists():
                filename = f"{default_name}_{counter}.json"
                counter += 1
                filepath = self.recordings_dir / filename
        
        EventSerializer.save(self.recorded_events, filepath)
        
        item = QListWidgetItem(f"📁 {filepath.stem}")
        item.setData(Qt.UserRole, str(filepath))
        self.list_recordings.addItem(item)
        
        self._generate_script_file(filepath)
        
        QMessageBox.information(self, "保存成功", f"录制已保存到:\n{filepath}")
    
    def _generate_script_file(self, record_file):
        scripts_dir = Path(__file__).parent.parent.parent / "scripts"
        script_file = scripts_dir / f"{record_file.stem}.py"
        
        try:
            generate_script(self.recorded_events, script_file, str(record_file))
        except Exception as e:
            logger.error(f"Error generating script: {e}")
    
    def start_playback(self):
        current_item = self.list_recordings.currentItem()
        if not current_item and not self.current_file:
            QMessageBox.warning(self, "警告", "请选择要播放的录制文件\n或双击列表中的文件")
            return
        
        filepath = self.current_file if self.current_file else current_item.data(Qt.UserRole)
        
        try:
            self.playback_engine.load(filepath)
            self.playback_engine.play()
            
            self.is_playing = True
            self.btn_play.setEnabled(False)
            self.btn_record.setEnabled(False)
            self.label_status.setText("▶ 播放中")
            self.label_status.setStyleSheet("color: #2196F3; font-weight: bold;")
            self.statusBar().showMessage(f"正在回放: {Path(filepath).name} (F10播放, Esc停止)")
            
            logger.info(f"Playback started: {filepath}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载失败: {str(e)}")
    
    def stop_playback(self):
        if self.is_playing:
            self.playback_engine.stop()
            self.is_playing = False
            self.btn_play.setEnabled(True)
            self.btn_record.setEnabled(True)
            self.label_status.setText("● 待命")
            self.label_status.setStyleSheet("color: #4CAF50; font-weight: bold;")
            self.statusBar().showMessage("回放已停止")
            logger.info("Playback stopped by user")
    
    def on_new_event(self, event):
        event_type = event.type.value
        data = event.data
        
        self.preview_panel.clear()
        
        if event_type == "mouse_move":
            x, y = data.get('x', 0), data.get('y', 0)
            self.preview_panel.set_mouse_position(x, y)
        elif event_type == "mouse_click":
            x, y = data.get('x', 0), data.get('y', 0)
            self.preview_panel.add_mouse_click(x, y, data.get('button', ''))
        elif event_type == "mouse_release":
            x, y = data.get('x', 0), data.get('y', 0)
            self.preview_panel.set_mouse_position(x, y)
        elif event_type == "key_press":
            key = data.get('key', '')
            self.preview_panel.show_key(key)
        elif event_type == "key_release":
            key = data.get('key', '')
            self.preview_panel.hide_key(key)
        
        count = len(self.recorded_events) + 1
        self.label_event_count.setText(f"事件: {count}")
    
    def on_item_double_clicked(self, item):
        filepath = item.data(Qt.UserRole)
        
        try:
            data = EventSerializer.load(filepath)
            events = data["events"]
            metadata = data["metadata"]
            
            self.preview_panel.clear()
            
            self.current_file = filepath
            self.btn_play.setEnabled(True)
            self.btn_export_script.setEnabled(True)
            
            self.statusBar().showMessage(f"已加载: {Path(filepath).name} | {len(events)}个事件 | {metadata['resolution']['width']}x{metadata['resolution']['height']}")
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"加载失败: {str(e)}")
    
    def on_playback_progress(self, current, total, event=None):
        self.label_event_count.setText(f"播放: {current}/{total}")
        
        if event:
            event_type = event.type.value
            data = event.data
            
            if event_type == "mouse_move":
                x, y = data.get('x', 0), data.get('y', 0)
                self.preview_panel.set_mouse_position(x, y)
            elif event_type == "mouse_click":
                x, y = data.get('x', 0), data.get('y', 0)
                self.preview_panel.add_mouse_click(x, y, data.get('button', ''))
            elif event_type == "mouse_release":
                x, y = data.get('x', 0), data.get('y', 0)
                self.preview_panel.set_mouse_position(x, y)
            elif event_type == "key_press":
                key = data.get('key', '')
                self.preview_panel.show_key(key)
            elif event_type == "key_release":
                key = data.get('key', '')
                self.preview_panel.hide_key(key)
    
    def on_playback_complete(self):
        self.is_playing = False
        self.btn_play.setEnabled(True)
        self.btn_record.setEnabled(True)
        self.label_status.setText("● 待命")
        self.label_status.setStyleSheet("color: #4CAF50; font-weight: bold;")
        self.label_event_count.setText("事件: 0")
        self.statusBar().showMessage("回放完成")
        self.preview_panel.clear()
        
        logger.info("Playback completed")
    
    def update_duration(self):
        if self.is_recording:
            import time
            elapsed = int(time.time() - self.recording_start_time)
            minutes = elapsed // 60
            seconds = elapsed % 60
            self.label_duration.setText(f"时长: {minutes:02d}:{seconds:02d}")
    
    def _update_resolution_label(self):
        from jiesheng.core.serializer import get_screen_resolution
        resolution = get_screen_resolution()
        self.label_resolution.setText(f"分辨率: {resolution['width']}×{resolution['height']}")
    
    def export_script(self):
        if not self.current_file:
            QMessageBox.warning(self, "警告", "请先选择一个录制文件")
            return
        
        try:
            from pathlib import Path
            scripts_dir = Path(__file__).parent.parent.parent / "scripts"
            
            data = EventSerializer.load(self.current_file)
            events = data["events"]
            
            script_file = scripts_dir / f"{Path(self.current_file).stem}.py"
            generate_script(events, script_file, self.current_file)
            
            QMessageBox.information(self, "导出成功", f"脚本已保存到:\n{script_file}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def show_task_dialog(self):
        from jiesheng.gui.task_dialog import TaskDialog
        dialog = TaskDialog(self, self.task_scheduler)
        dialog.exec_()
    
    def show_settings(self):
        from jiesheng.gui.settings_dialog import SettingsDialog
        dialog = SettingsDialog(self)
        if dialog.exec_():
            self.update_recordings_dir()
            self.load_recordings()
            self.reload_shortcuts()
            self.statusBar().showMessage("设置已更新")
    
    def reload_shortcuts(self):
        from PyQt5.QtWidgets import QShortcut
        for shortcut in self.findChildren(QShortcut):
            shortcut.setEnabled(False)
            shortcut.deleteLater()
        self.setup_shortcuts()
        self.statusBar().showMessage("快捷键已更新")
    
    def closeEvent(self, event):
        self.task_scheduler.stop()
        if self.is_recording:
            self.stop_recording()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("结绳")
    app.setApplicationVersion("1.0.0")
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    logger.info("Application started")
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
