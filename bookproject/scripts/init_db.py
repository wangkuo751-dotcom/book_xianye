import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from app.database import reset_database


if __name__ == "__main__":
    reset_database()
    print("Initialized bookstore.db with tables and seed data.")
