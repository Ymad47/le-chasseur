"""
Configuration loader for Le-Chasseur
"""

import yaml
from pathlib import Path
from pydantic import BaseModel
from typing import Dict, Any, Optional

class RedisConfig(BaseModel):
    host: str = "localhost"
    port: int = 6379
    db: int = 0

class LoggingConfig(BaseModel):
    level: str = "INFO"
    file: str = "logs/hunter.log"

class DedupConfig(BaseModel):
    window_hours: int = 24
    fingerprint_algorithm: str = "sha256"
    similarity_threshold: float = 0.8

class LeCoqConfig(BaseModel):
    enabled: bool = False
    api_url: str = "http://localhost:8000/api/v1/ingest"
    api_key: str = ""

class ApiModeConfig(BaseModel):
    enabled: bool = False
    le_coq_url: str = "http://localhost:8000"
    api_key: str = ""

class Config(BaseModel):
    redis: RedisConfig
    output_dir: str = "output"
    logging: LoggingConfig
    hunters: Dict[str, Dict[str, Any]]
    dedup: DedupConfig
    le_coq: LeCoqConfig = LeCoqConfig()
    api_mode: ApiModeConfig = ApiModeConfig()

def load_config(config_path: str = "config.local.yaml") -> Config:
    """Load configuration from YAML file"""
    path = Path(config_path)
    
    if not path.exists():
        path = Path("config.yaml")
    
    if not path.exists():
        raise FileNotFoundError("No config file found (config.local.yaml or config.yaml)")
    
    with open(path, 'r') as f:
        data = yaml.safe_load(f)
    
    return Config(**data)
