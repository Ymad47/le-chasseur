# Le-Chasseur Poller

Scans `output/entities/` for new JSON files and ingests them into Le Coq's PostgreSQL database.

## Usage

```bash
# Set environment variables
export DATABASE_URL="postgresql://user:pass@localhost:5432/le_coq"
export LE_CHASSEUR_OUTPUT_DIR="/home/yaya/le-chasseur/output"  # optional
export POLL_INTERVAL_SECS="300"  # optional, default: 5 minutes

# Run poller
cd /home/yaya/le-chasseur
source venv/bin/activate
python poller.py
```

## How it works

1. **Scans** `output/entities/*.json` every 5 minutes (configurable)
2. **Parses** timestamp from filename: `YYYYMMDD_HHMMSS_source.json`
3. **Skips** already processed files (deduplication)
4. **Ingests** entities into PostgreSQL `entities` table
5. **Upserts** on conflict (id-based)

## File format

```json
{
  "source": "wikipedia",
  "collected_at": "2026-08-04T14:51:25Z",
  "entities": [
    {
      "id": "Q142",
      "type": "Country",
      "name": "France",
      "aliases": ["French Republic", "République française"],
      "properties": {
        "population": 67000000,
        "capital": "Paris"
      }
    }
  ]
}
```

## Systemd service (optional)

Create `/etc/systemd/system/le-chasseur-poller.service`:

```ini
[Unit]
Description=Le-Chasseur JSON Poller
After=network.target postgresql.service

[Service]
Type=simple
User=yaya
WorkingDirectory=/home/yaya/le-chasseur
Environment="DATABASE_URL=postgresql://..."
Environment="LE_CHASSEUR_OUTPUT_DIR=/home/yaya/le-chasseur/output"
Environment="POLL_INTERVAL_SECS=300"
ExecStart=/home/yaya/le-chasseur/venv/bin/python poller.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl daemon-reload
sudo systemctl enable le-chasseur-poller
sudo systemctl start le-chasseur-poller
```
