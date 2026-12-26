import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent
KB_DIR = ROOT_DIR / "data" / "kb"
INDEX_PATH = ROOT_DIR / "data" / "index.json"
CHROMA_DIR = ROOT_DIR / "chroma_db"
EVAL_PATH = ROOT_DIR / "data" / "eval" / "eval_dataset.json"
