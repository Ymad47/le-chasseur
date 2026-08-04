#!/usr/bin/env python3
"""
Le-Chasseur → Le Coq Poller
Scans output/entities/ for new JSON files and ingests them into PostgreSQL
"""

import os
import sys
import json
import asyncio
import asyncpg
from pathlib import Path
from datetime import datetime
from typing import Set, Optional, Tuple

class Poller:
    def __init__(self):
        self.output_dir = Path(os.environ.get(
            "LE_CHASSEUR_OUTPUT_DIR", 
            "/home/yaya/le-chasseur/output"
        ))
        self.poll_interval = int(os.environ.get("POLL_INTERVAL_SECS", "300"))
        self.database_url = os.environ["DATABASE_URL"]
        self.processed_files: Set[str] = set()
        self.last_processed_time: Optional[datetime] = None
        self.pool = None
    
    async def connect(self):
        """Connect to PostgreSQL"""
        self.pool = await asyncpg.create_pool(self.database_url)
        print(f"✓ Connected to PostgreSQL")
    
    async def close(self):
        """Close connection"""
        if self.pool:
            await self.pool.close()
    
    def extract_timestamp(self, filename: str) -> Optional[datetime]:
        """Extract timestamp from filename: YYYYMMDD_HHMMSS_source.json"""
        parts = filename.split('_')
        if len(parts) >= 2:
            date_str, time_str = parts[0], parts[1]
            if len(date_str) == 8 and len(time_str) == 6:
                try:
                    dt_str = f"{date_str}-{time_str[:2]}:{time_str[2:4]}:{time_str[4:6]}Z"
                    return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
                except:
                    pass
        return None
    
    async def ingest_file(self, path: Path) -> int:
        """Ingest a single JSON file into PostgreSQL"""
        try:
            with open(path) as f:
                data = json.load(f)
            
            source = data.get("source", "unknown")
            collected_at = data.get("collected_at")
            entities = data.get("entities", [])
            
            if not entities:
                return 0
            
            print(f"Processing {path.name} from {source} with {len(entities)} entities")
            
            ingested = 0
            async with self.pool.acquire() as conn:
                for entity in entities:
                    try:
                        await conn.execute("""
                            INSERT INTO entities (id, name, entity_type, aliases, properties, sources, created_at)
                            VALUES ($1, $2, $3, $4, $5, $6, COALESCE($7::timestamp, NOW()))
                            ON CONFLICT (id) DO UPDATE SET
                                name = EXCLUDED.name,
                                entity_type = EXCLUDED.entity_type,
                                aliases = EXCLUDED.aliases,
                                properties = EXCLUDED.properties,
                                sources = EXCLUDED.sources,
                                updated_at = NOW()
                        """,
                            entity.get("id"),
                            entity.get("name"),
                            entity.get("type"),
                            entity.get("aliases", []),
                            json.dumps(entity.get("properties", {})),
                            [source],
                            collected_at
                        )
                        ingested += 1
                    except Exception as e:
                        print(f"  ✗ Failed to insert {entity.get('id')}: {e}")
            
            return ingested
            
        except Exception as e:
            print(f"✗ Failed to ingest {path.name}: {e}")
            return 0
    
    async def poll_and_ingest(self) -> int:
        """Scan for new files and ingest them"""
        entities_dir = self.output_dir / "entities"
        
        if not entities_dir.exists():
            return 0
        
        total_ingested = 0
        new_files = []
        
        # Scan for JSON files
        for path in entities_dir.glob("*.json"):
            filename = path.name
            
            if filename in self.processed_files:
                continue
            
            timestamp = self.extract_timestamp(filename)
            if timestamp and (self.last_processed_time is None or timestamp > self.last_processed_time):
                new_files.append((path, filename, timestamp))
        
        # Sort by timestamp (oldest first)
        new_files.sort(key=lambda x: x[2])
        
        # Process new files
        for path, filename, timestamp in new_files:
            count = await self.ingest_file(path)
            if count > 0:
                print(f"  ✓ Ingested {count} entities from {filename}")
                total_ingested += count
                self.processed_files.add(filename)
                self.last_processed_time = timestamp
        
        return total_ingested
    
    async def run(self):
        """Main polling loop"""
        print(f"🔍 Starting Le-Chasseur poller")
        print(f"  Output dir: {self.output_dir}")
        print(f"  Poll interval: {self.poll_interval}s")
        
        await self.connect()
        
        try:
            while True:
                try:
                    ingested = await self.poll_and_ingest()
                    if ingested > 0:
                        print(f"✓ Total ingested: {ingested} entities\n")
                except Exception as e:
                    print(f"✗ Poll error: {e}\n")
                
                await asyncio.sleep(self.poll_interval)
        except KeyboardInterrupt:
            print("\nStopping poller...")
        finally:
            await self.close()

async def main():
    if "DATABASE_URL" not in os.environ:
        print("✗ DATABASE_URL environment variable not set")
        sys.exit(1)
    
    poller = Poller()
    await poller.run()

if __name__ == "__main__":
    asyncio.run(main())
