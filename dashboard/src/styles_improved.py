"""
Backward-compatibility shim.
The canonical styles module is now `styles.py` (imported across all
dashboard pages as `from src.styles import ...`). This file is kept so
that any external reference to `styles_improved` still works.
"""
from .styles import *  # noqa: F401,F403
