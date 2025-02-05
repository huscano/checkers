"""Checkers package.

This is the main package for the Checkers project, containing:
- `src`: The source code for the checkers game.
- `tests`: Unit tests for the checkers game.
"""

# Expose the submodules
from . import src
from . import tests

# Version of the checkers package
__version__ = "1.0.0"

__all__ = ["src", "tests"]
