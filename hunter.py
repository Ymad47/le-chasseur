#!/usr/bin/env python3
"""
Le-Chasseur CLI
Collecteur de données OSINT pour Le Coq
"""

import sys
import asyncio
from pathlib import Path

from rich.console import Console
from rich.table import Table

from core.config import load_config, Config, DedupConfig
from core.storage import Storage
from core.dedup import Deduplicator
from hunters import get_hunters

console = Console()

def cmd_run(hunter_name: str = None):
    """Run hunters"""
    config = load_config()
    storage = Storage(config.output_dir, config.api_mode if hasattr(config, 'api_mode') else None)
    dedup = Deduplicator(config.dedup)
    
    hunters = get_hunters()
    
    if hunter_name:
        if hunter_name not in hunters:
            console.print(f"[red]Hunter '{hunter_name}' not found[/]")
            sys.exit(1)
        hunters_to_run = [hunters[hunter_name]]
    else:
        hunters_to_run = [h for h in hunters.values() if config.hunters.get(h.name, {}).get('enabled', False)]
    
    console.print(f"[green]Running {len(hunters_to_run)} hunters...[/]")
    
    for hunter in hunters_to_run:
        console.print(f"[blue]→ {hunter.name}[/]")
        try:
            results = asyncio.run(hunter.fetch())
            deduped = dedup.deduplicate(results)
            storage.write(hunter.name, deduped)
            console.print(f"  [green]✓ {len(deduped)} entities stored[/]")
        except Exception as e:
            console.print(f"  [red]✗ Error: {e}[/]")
            import traceback
            traceback.print_exc()

def cmd_validate():
    """Validate configuration"""
    try:
        config = load_config()
        console.print("[green]✓ Config loaded successfully[/]")
        console.print(f"  Output dir: {config.output_dir}")
        console.print(f"  Redis: {config.redis.host}:{config.redis.port}")
        console.print(f"  Enabled hunters: {len([h for h in config.hunters if config.hunters[h].get('enabled', False)])}")
    except Exception as e:
        console.print(f"[red]✗ Config error: {e}[/]")
        sys.exit(1)

def cmd_status():
    """Show hunter status"""
    config = load_config()
    hunters = get_hunters()
    
    table = Table(title="Le-Chasseur Hunters")
    table.add_column("Hunter", style="cyan")
    table.add_column("Enabled", style="green")
    table.add_column("Schedule", style="yellow")
    table.add_column("Rate Limit", style="magenta")
    
    for name, hunter_config in config.hunters.items():
        enabled = "[✓]" if hunter_config.get('enabled', False) else "[✗]"
        schedule = hunter_config.get('schedule', 'N/A')
        rate_limit = f"{hunter_config.get('rate_limit', 1)}s"
        table.add_row(name, enabled, schedule, rate_limit)
    
    console.print(table)

def main():
    if len(sys.argv) < 2:
        console.print("[bold]Le-Chasseur[/] - OSINT Data Collector")
        console.print("\nUsage:")
        console.print("  python hunter.py run [hunter]  - Run hunters")
        console.print("  python hunter.py validate      - Validate config")
        console.print("  python hunter.py status        - Show status")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "run":
        hunter_name = sys.argv[2] if len(sys.argv) > 2 else None
        cmd_run(hunter_name)
    elif command == "validate":
        cmd_validate()
    elif command == "status":
        cmd_status()
    else:
        console.print(f"[red]Unknown command: {command}[/]")
        sys.exit(1)

if __name__ == "__main__":
    main()
