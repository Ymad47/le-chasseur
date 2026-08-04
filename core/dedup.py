"""
Deduplication engine for Le-Chasseur
"""

import hashlib
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

class Deduplicator:
    """
    Deduplicate entities using fingerprinting
    
    Algorithm:
    1. Generate fingerprint from entity attributes
    2. Check if fingerprint seen in last N hours
    3. If yes → skip (duplicate)
    4. If no → store fingerprint + entity
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.window_hours = config.get('window_hours', 24)
        self.algorithm = config.get('fingerprint_algorithm', 'sha256')
        self.seen_fingerprints: Dict[str, datetime] = {}
    
    def generate_fingerprint(self, entity: Dict[str, Any]) -> str:
        """
        Generate unique fingerprint for an entity
        
        Fingerprint based on:
        - Entity type
        - Name (normalized)
        - Source
        - Date (if available)
        """
        entity_type = entity.get('entity_type', '').lower().strip()
        name = entity.get('name', '').lower().strip()
        source = entity.get('properties', {}).get('source', '')
        
        # Try to extract date from properties
        date = entity.get('properties', {}).get('date', '')
        if not date and 'timestamp' in entity.get('properties', {}):
            date = str(entity['properties']['timestamp'])[:8]  # YYYYMMDD
        
        # Create fingerprint key
        key = f"{entity_type}|{name}|{source}|{date}"
        
        # Hash it
        if self.algorithm == 'sha256':
            return hashlib.sha256(key.encode()).hexdigest()[:16]
        elif self.algorithm == 'md5':
            return hashlib.md5(key.encode()).hexdigest()[:16]
        else:
            return hashlib.sha256(key.encode()).hexdigest()[:16]
    
    def is_duplicate(self, entity: Dict[str, Any]) -> bool:
        """Check if entity is a duplicate"""
        fp = self.generate_fingerprint(entity)
        
        if fp in self.seen_fingerprints:
            last_seen = self.seen_fingerprints[fp]
            if datetime.now() - last_seen < timedelta(hours=self.window_hours):
                return True
        
        return False
    
    def deduplicate(self, entities: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Remove duplicates from entity list"""
        deduped = []
        
        for entity in entities:
            if not self.is_duplicate(entity):
                fp = self.generate_fingerprint(entity)
                self.seen_fingerprints[fp] = datetime.now()
                deduped.append(entity)
        
        return deduped
