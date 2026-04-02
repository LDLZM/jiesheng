import json
from pathlib import Path
from typing import List, Optional, Callable
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger

from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


class ScheduledTask:
    def __init__(self, id: str, name: str, script_path: str, schedule: dict, enabled: bool = True):
        self.id = id
        self.name = name
        self.script_path = script_path
        self.schedule = schedule
        self.enabled = enabled
        self.last_run: Optional[datetime] = None
        self.next_run: Optional[datetime] = None
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "script_path": self.script_path,
            "schedule": self.schedule,
            "enabled": self.enabled,
            "last_run": self.last_run.isoformat() if self.last_run else None,
            "next_run": self.next_run.isoformat() if self.next_run else None
        }
    
    @staticmethod
    def from_dict(data: dict) -> "ScheduledTask":
        task = ScheduledTask(
            id=data["id"],
            name=data["name"],
            script_path=data["script_path"],
            schedule=data["schedule"],
            enabled=data.get("enabled", True)
        )
        if data.get("last_run"):
            task.last_run = datetime.fromisoformat(data["last_run"])
        return task


class TaskScheduler:
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = Path(config_file) if config_file else Path.home() / ".jiesheng" / "tasks.json"
        self.tasks: List[ScheduledTask] = []
        self.scheduler = BackgroundScheduler()
        self._load_tasks()
    
    def _load_tasks(self):
        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for task_data in data.get("tasks", []):
                        self.tasks.append(ScheduledTask.from_dict(task_data))
                logger.info(f"Loaded {len(self.tasks)} tasks")
            except Exception as e:
                logger.error(f"Error loading tasks: {e}")
    
    def _save_tasks(self):
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump({
                "tasks": [task.to_dict() for task in self.tasks]
            }, f, indent=2, ensure_ascii=False)
    
    def add_task(self, task: ScheduledTask):
        self.tasks.append(task)
        self._save_tasks()
        if task.enabled:
            self._schedule_task(task)
        logger.info(f"Added task: {task.name}")
    
    def remove_task(self, task_id: str):
        self.scheduler.remove_job(task_id)
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self._save_tasks()
        logger.info(f"Removed task: {task_id}")
    
    def enable_task(self, task_id: str):
        for task in self.tasks:
            if task.id == task_id:
                task.enabled = True
                self._schedule_task(task)
                self._save_tasks()
                break
    
    def disable_task(self, task_id: str):
        self.scheduler.remove_job(task_id)
        for task in self.tasks:
            if task.id == task_id:
                task.enabled = False
                self._save_tasks()
                break
    
    def _schedule_task(self, task: ScheduledTask):
        trigger = self._create_trigger(task.schedule)
        if trigger:
            self.scheduler.add_job(
                self._execute_task,
                trigger,
                id=task.id,
                args=[task],
                replace_existing=True
            )
            logger.info(f"Scheduled task: {task.name}")
    
    def _create_trigger(self, schedule: dict):
        trigger_type = schedule.get("type", "interval")
        
        if trigger_type == "cron":
            return CronTrigger(
                hour=schedule.get("hour"),
                minute=schedule.get("minute"),
                day_of_week=schedule.get("day_of_week")
            )
        elif trigger_type == "interval":
            return IntervalTrigger(
                seconds=schedule.get("seconds"),
                minutes=schedule.get("minutes"),
                hours=schedule.get("hours")
            )
        return None
    
    def _execute_task(self, task: ScheduledTask):
        try:
            from jiesheng.core.event_playback import PlaybackEngine
            engine = PlaybackEngine(task.script_path)
            engine.play()
            task.last_run = datetime.now()
            self._save_tasks()
            logger.info(f"Executed task: {task.name}")
        except Exception as e:
            logger.error(f"Error executing task {task.name}: {e}")
    
    def start(self):
        if not self.scheduler.running:
            self.scheduler.start()
            for task in self.tasks:
                if task.enabled:
                    self._schedule_task(task)
            logger.info("Task scheduler started")
    
    def stop(self):
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Task scheduler stopped")
    
    def get_tasks(self) -> List[ScheduledTask]:
        return self.tasks.copy()
    
    def get_task(self, task_id: str) -> Optional[ScheduledTask]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
