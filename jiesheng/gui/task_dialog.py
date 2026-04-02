from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget, QListWidgetItem, QMessageBox, QWidget, QComboBox, QSpinBox, QCheckBox, QGroupBox, QLineEdit, QFormLayout
from PyQt5.QtCore import Qt, pyqtSignal

from jiesheng.core.scheduler import TaskScheduler, ScheduledTask
from jiesheng.utils.config import config
from pathlib import Path
import uuid

class TaskDialog(QDialog):
    def __init__(self, parent=None, task_scheduler=None):
        super().__init__(parent)
        self.task_scheduler = task_scheduler
        self.setWindowTitle("定时任务管理")
        self.setMinimumSize(500, 400)
        self.init_ui()
        self.load_tasks()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        task_list_label = QLabel("任务列表")
        task_list_label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(task_list_label)
        
        self.task_list = QListWidget()
        layout.addWidget(self.task_list)
        
        buttons = QHBoxLayout()
        self.btn_add = QPushButton("添加任务")
        self.btn_add.clicked.connect(self.add_task)
        self.btn_edit = QPushButton("编辑任务")
        self.btn_edit.clicked.connect(self.edit_task)
        self.btn_delete = QPushButton("删除任务")
        self.btn_delete.clicked.connect(self.delete_task)
        self.btn_run = QPushButton("立即执行")
        self.btn_run.clicked.connect(self.run_task)
        
        buttons.addWidget(self.btn_add)
        buttons.addWidget(self.btn_edit)
        buttons.addWidget(self.btn_delete)
        buttons.addWidget(self.btn_run)
        layout.addLayout(buttons)
        
        info_label = QLabel("提示: 定时任务将执行对应的录制脚本")
        info_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(info_label)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)
    
    def load_tasks(self):
        self.task_list.clear()
        tasks = self.task_scheduler.get_tasks()
        for task in tasks:
            status = "启用" if task.enabled else "禁用"
            schedule_text = self._format_schedule(task.schedule)
            item_text = f"{task.name} [{status}] - {schedule_text}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.UserRole, task.id)
            self.task_list.addItem(item)
    
    def _format_schedule(self, schedule):
        schedule_type = schedule.get("type", "interval")
        if schedule_type == "interval":
            minutes = schedule.get("minutes", 0)
            hours = schedule.get("hours", 0)
            if hours > 0:
                return f"每 {hours} 小时"
            elif minutes > 0:
                return f"每 {minutes} 分钟"
            return "立即"
        elif schedule_type == "cron":
            return f"每天 {schedule.get('hour', 0):02d}:{schedule.get('minute', 0):02d}"
        return "未知"
    
    def add_task(self):
        dialog = TaskEditDialog(self)
        if dialog.exec_():
            task = dialog.get_task()
            self.task_scheduler.add_task(task)
            self.load_tasks()
            QMessageBox.information(self, "成功", "任务已添加")
    
    def edit_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择一个任务")
            return
        
        task_id = current_item.data(Qt.UserRole)
        task = self.task_scheduler.get_task(task_id)
        if not task:
            return
        
        dialog = TaskEditDialog(self, task)
        if dialog.exec_():
            updated_task = dialog.get_task()
            self.task_scheduler.remove_task(task_id)
            self.task_scheduler.add_task(updated_task)
            self.load_tasks()
            QMessageBox.information(self, "成功", "任务已更新")
    
    def delete_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择一个任务")
            return
        
        reply = QMessageBox.question(self, "确认删除", "确定要删除这个任务吗?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            task_id = current_item.data(Qt.UserRole)
            self.task_scheduler.remove_task(task_id)
            self.load_tasks()
    
    def run_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "警告", "请先选择一个任务")
            return
        
        task_id = current_item.data(Qt.UserRole)
        task = self.task_scheduler.get_task(task_id)
        if task:
            try:
                self.task_scheduler._execute_task(task)
                QMessageBox.information(self, "成功", "任务已开始执行")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"执行失败: {str(e)}")


class TaskEditDialog(QDialog):
    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.task = task
        self.setWindowTitle("编辑任务" if task else "添加任务")
        self.setMinimumSize(400, 350)
        self.init_ui()
        if task:
            self.load_task(task)
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("任务名称")
        form.addRow("任务名称:", self.name_input)
        
        scripts_dir = Path(__file__).parent.parent.parent / "scripts"
        script_files = list(scripts_dir.glob("*.py"))
        script_names = [str(f.stem) for f in script_files] if script_files else []
        
        self.script_combo = QComboBox()
        self.script_combo.addItems(script_names)
        form.addRow("执行脚本:", self.script_combo)
        
        schedule_group = QGroupBox("执行计划")
        schedule_layout = QVBoxLayout()
        
        self.schedule_type = QComboBox()
        self.schedule_type.addItems(["间隔执行", "每天定时"])
        self.schedule_type.currentIndexChanged.connect(self.on_schedule_type_changed)
        schedule_layout.addWidget(self.schedule_type)
        
        self.interval_widget = QWidget()
        interval_layout = QHBoxLayout(self.interval_widget)
        interval_layout.addWidget(QLabel("每隔"))
        self.interval_hours = QSpinBox()
        self.interval_hours.setRange(0, 24)
        self.interval_hours.setSuffix(" 小时")
        self.interval_minutes = QSpinBox()
        self.interval_minutes.setRange(1, 59)
        self.interval_minutes.setSuffix(" 分钟")
        interval_layout.addWidget(self.interval_hours)
        interval_layout.addWidget(self.interval_minutes)
        schedule_layout.addWidget(self.interval_widget)
        
        self.daily_widget = QWidget()
        daily_layout = QHBoxLayout(self.daily_widget)
        daily_layout.addWidget(QLabel("每天"))
        self.daily_hour = QSpinBox()
        self.daily_hour.setRange(0, 23)
        self.daily_hour.setSuffix(" 点")
        self.daily_minute = QSpinBox()
        self.daily_minute.setRange(0, 59)
        self.daily_minute.setSuffix(" 分")
        daily_layout.addWidget(self.daily_hour)
        daily_layout.addWidget(self.daily_minute)
        self.daily_widget.setVisible(False)
        schedule_layout.addWidget(self.daily_widget)
        
        schedule_group.setLayout(schedule_layout)
        form.addRow("执行时间:", schedule_group)
        
        self.enabled_check = QCheckBox("启用任务")
        self.enabled_check.setChecked(True)
        form.addRow("", self.enabled_check)
        
        layout.addLayout(form)
        
        buttons = QHBoxLayout()
        btn_save = QPushButton("保存")
        btn_save.clicked.connect(self.accept)
        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        buttons.addStretch()
        buttons.addWidget(btn_save)
        buttons.addWidget(btn_cancel)
        layout.addLayout(buttons)
    
    def on_schedule_type_changed(self, index):
        self.interval_widget.setVisible(index == 0)
        self.daily_widget.setVisible(index == 1)
    
    def load_task(self, task):
        self.name_input.setText(task.name)
        script_name = Path(task.script_path).stem
        index = self.script_combo.findText(script_name)
        if index >= 0:
            self.script_combo.setCurrentIndex(index)
        
        schedule_type = task.schedule.get("type", "interval")
        if schedule_type == "interval":
            self.schedule_type.setCurrentIndex(0)
            self.interval_hours.setValue(task.schedule.get("hours", 0))
            self.interval_minutes.setValue(task.schedule.get("minutes", 1))
        else:
            self.schedule_type.setCurrentIndex(1)
            self.daily_hour.setValue(task.schedule.get("hour", 0))
            self.daily_minute.setValue(task.schedule.get("minute", 0))
        
        self.enabled_check.setChecked(task.enabled)
    
    def get_task(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "警告", "请输入任务名称")
            return None
        
        script_name = self.script_combo.currentText()
        scripts_dir = Path(__file__).parent.parent.parent / "scripts"
        script_path = str(scripts_dir / f"{script_name}.py")
        
        if self.schedule_type.currentIndex() == 0:
            schedule = {
                "type": "interval",
                "hours": self.interval_hours.value(),
                "minutes": self.interval_minutes.value()
            }
        else:
            schedule = {
                "type": "cron",
                "hour": self.daily_hour.value(),
                "minute": self.daily_minute.value()
            }
        
        task_id = self.task.id if self.task else str(uuid.uuid4())
        
        return ScheduledTask(
            id=task_id,
            name=name,
            script_path=script_path,
            schedule=schedule,
            enabled=self.enabled_check.isChecked()
        )
