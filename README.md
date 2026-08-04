# Le-Chasseur

**Collecteur de données OSINT pour Le Coq**

Le-Chasseur est un outil de collecte autonome qui scrape, déduplique et prépare les données pour ingestion par Le Coq.

## Architecture

```
Le-Chasseur (Python) → JSON files → Le Coq (Rust) → PostgreSQL
```

## Installation

```bash
# Clone
git clone https://github.com/Ymad47/le-chasseur.git
cd le-chasseur

# Virtualenv
python3 -m venv venv
source venv/bin/activate

# Dependencies
pip install -r requirements.txt

# Config
cp config.yaml config.local.yaml
# Edit config.local.yaml with your settings
```

## Usage

```bash
# Run all hunters
python hunter.py run

# Run specific hunter
python hunter.py run gdelt

# Validate config
python hunter.py validate

# Check status
python hunter.py status
```

## Output

Les fichiers JSON sont écrits dans `output/` :
- `output/entities/YYYYMMDD_HHMMSS_<source>.json`
- `output/events/YYYYMMDD_HHMMSS_<source>.json`
- `output/relationships/YYYYMMDD_HHMMSS_<source>.json`

Le Coq poll ce dossier et ingère automatiquement.

## Structure

```
le-chasseur/
├── hunters/           # Sources individuelles
├── core/              # Core logic (dedup, queue, storage)
├── output/            # JSON output (gitignored)
├── logs/              # Logs (gitignored)
├── tests/             # Tests
├── hunter.py          # CLI entry point
├── config.yaml        # Config template
├── config.local.yaml  # Local config (gitignored)
└── requirements.txt   # Dependencies
```

## License

AGPL-3.0
