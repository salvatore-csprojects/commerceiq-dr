"""Run from any working directory: python scripts/run_project.py."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

if __name__ == '__main__':
    from src.pipeline import run
    run(ROOT)
    from scripts.build_notebook import build
    build(ROOT)
