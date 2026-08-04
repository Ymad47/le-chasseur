"""
Storage engine for Le-Chasseur
Writes JSON files for Le Coq ingestion
"""

import json
import httpx
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

class Storage:
    """
    Write collected data to JSON files
    
    Output format:
    output/entities/YYYYMMDD_HHMMSS_<source>.json
    output/events/YYYYMMDD_HHMMSS_<source>.json
    output/relationships/YYYYMMDD_HHMMSS_<source>.json
    """
    
    def __init__(self, output_dir: str, api_mode: Optional[Dict[str, Any]] = None):
        self.output_dir = Path(output_dir)
        self.entities_dir = self.output_dir / "entities"
        self.events_dir = self.output_dir / "events"
        self.relationships_dir = self.output_dir / "relationships"
        self.api_mode = api_mode or {}
        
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
        
        # POST to Le Coq API if enabled
        if self.api_mode.get('enabled', False):
            self._post_to_le_coq(source, entities, events, relationships)
    
    def _post_to_le_coq(self, source: str, entities: List, events: List, relationships: List):
        """POST collected data to Le Coq API"""
        le_coq_url = self.api_mode.get('le_coq_url', 'http://localhost:8000')
        api_key = self.api_mode.get('api_key', '')
        
        ingest_url = f"{le_coq_url}/api/v1/ingest"
        headers = {}
        if api_key:
            headers['X-API-Key'] = api_key
        
        payload = {
            "source": source,
            "query": {},
            "deduplicate": True
        }
        
        try:
            # Send entities one by one (Le Coq expects array from plugin)
            if entities:
                with httpx.Client() as client:
                    # Send each entity individually to match plugin format
                    for entity in entities:
                        resp = client.post(ingest_url, json=payload, headers=headers, timeout=10.0)
                        if resp.status_code == 200:
                            print(f"  [green]✓ Posted to Le Coq API[/]")
                        else:
                            print(f"  [red]✗ Le Coq API error: {resp.status_code}[/]")
        except Exception as e:
            print(f"  [yellow]⚠ Le Coq API unreachable: {e}[/]")
