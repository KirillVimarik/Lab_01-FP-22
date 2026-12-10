"""Додає корінь проєкту в sys.path, щоб тести бачили core.py."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
