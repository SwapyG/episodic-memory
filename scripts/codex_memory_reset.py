"""Explicit local owner maintenance, separate from the MCP tool interface."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from episodic_memory_codex.reset import main

if __name__ == '__main__':
    sys.exit(main())
