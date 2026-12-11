from pathlib import Path
ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "resources.json"
DB_DIR = ROOT_DIR / ".prepmate"
DB_PATH = DB_DIR / "prepmate.sqlite3"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5
