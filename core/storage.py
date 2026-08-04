"""
Storage engine for Le-Chasseur
Writes JSON files for Le Coq ingestion
"""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

class Storage:
    """
    Write collected data to JSON files
    
    Output format:
    output/entities/YYYYMMDD_HHMMSS_<source>.json
    output/events/YYYYMMDD_HHMMSS_<source>.json
    output/relationships/YYYYMMDD_HHMMSS_<source>.json
    """
    
    def __init__(self, output_dir: str):
        self.output_dir = Path(output_dir)
        self.entities_dir = self.output_dir / "entities"
        self.events_dir = self.output_dir / "events"
        self.relationships_dir = self.output_dir / "relationships"
        
        # Create directories
        self.entities_dir.mkdir(parents=True, exist_ok=True)
        self.events_dir.mkdir(parents=True, exist_ok=True)
        self.relationships_dir.mkdir(parents=True, exist_ok=True)
    
    def write(self, source: str, entities: List[Dict[str, Any]], 
              events: List[Dict[str, Any]] = None,
              relationships: List[Dict[str, Any]] = None):
        """Write data to JSON files"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Write entities
        if entities:
            filename = self.entities_dir / f"{timestamp}_{source}.json"
            data = {
                "source": source,
                "collected_at": datetime.now().isoformat(),
                "entities": entities
            }
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        
        # Write events
        if events:
            filename = self.events_dir / f"{timestamp}_{source}.json"
            data = {
                "source": source,
                "collected_at": datetime.now().isoformat(),
                "events": events
            }
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        
        # Write relationships
        if relationships:
            filename = self.relationships_dir / f"{timestamp}_{source}.json"
            data = {
                "source": source,
                "collected_at": datetime.now().isoformat(),
                "relationships": relationships
            }
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2, default=str)
