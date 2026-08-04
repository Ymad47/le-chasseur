"""
Queue engine for Le-Chasseur
Manages ingestion queue with Redis
"""

import json
import redis
from typing import Dict, Any, Optional
from datetime import datetime

class Queue:
    """
    Redis-based queue for ingestion jobs
    
    Queue structure:
    - Key: le-chasseur:queue
    - Value: JSON-encoded job
    """
    
    def __init__(self, redis_config: Dict[str, Any]):
        self.redis = redis.Redis(
            host=redis_config.get('host', 'localhost'),
            port=redis_config.get('port', 6379),
            db=redis_config.get('db', 0),
            decode_responses=True
        )
        self.queue_key = "le-chasseur:queue"
    
    def enqueue(self, source: str, data: Dict[str, Any]) -> str:
        """Add job to queue"""
        job = {
            "source": source,
            "data": data,
            "created_at": datetime.now().isoformat(),
            "status": "pending"
        }
        job_id = self.redis.rpush(self.queue_key, json.dumps(job, default=str))
        return str(job_id)
    
    def dequeue(self) -> Optional[Dict[str, Any]]:
        """Get next job from queue"""
        job_data = self.redis.lpop(self.queue_key)
        if job_data:
            return json.loads(job_data)
        return None
    
    def size(self) -> int:
        """Get queue size"""
        return self.redis.llen(self.queue_key)
    
    def clear(self):
        """Clear queue"""
        self.redis.delete(self.queue_key)
