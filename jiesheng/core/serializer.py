import json
from pathlib import Path
from typing import List, Dict, Any, Union
from datetime import datetime
import mss

from jiesheng.core.event_capture import Event, EventType
from jiesheng.utils.logger import get_logger

logger = get_logger(__name__)


def get_screen_resolution() -> Dict[str, int]:
    try:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            return {"width": monitor["width"], "height": monitor["height"]}
    except Exception:
        pass
    return {"width": 1920, "height": 1080}


class EventSerializer:
    @staticmethod
    def save(events: List[Event], filepath: Union[str, Path], metadata: Dict[str, Any] = None):
        filepath = Path(filepath)
        resolution = get_screen_resolution()
        
        data = {
            "version": "1.0",
            "created_at": datetime.now().isoformat(),
            "resolution": resolution,
            "event_count": len(events),
            "metadata": metadata or {},
            "events": []
        }
        
        for event in events:
            data["events"].append({
                "id": event.id,
                "timestamp": event.timestamp,
                "type": event.type.value,
                "data": event.data
            })
        
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Saved {len(events)} events to {filepath}")
        return filepath
    
    @staticmethod
    def load(filepath: Union[str, Path]) -> Dict[str, Any]:
        filepath = Path(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        events = []
        for e in data.get("events", []):
            event = Event(
                id=e["id"],
                timestamp=e["timestamp"],
                type=EventType(e["type"]),
                data=e["data"]
            )
            events.append(event)
        
        logger.info(f"Loaded {len(events)} events from {filepath}")
        return {
            "metadata": {
                "version": data.get("version"),
                "created_at": data.get("created_at"),
                "resolution": data.get("resolution"),
                "event_count": data.get("event_count")
            },
            "events": events
        }
    
    @staticmethod
    def load_events_only(filepath: Union[str, Path]) -> List[Event]:
        data = EventSerializer.load(filepath)
        return data["events"]
    
    @staticmethod
    def load_metadata_only(filepath: Union[str, Path]) -> Dict[str, Any]:
        filepath = Path(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        return {
            "version": data.get("version"),
            "created_at": data.get("created_at"),
            "resolution": data.get("resolution"),
            "event_count": data.get("event_count"),
            "metadata": data.get("metadata", {})
        }
