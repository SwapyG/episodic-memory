"""Source-tree launcher: no installation or network dependency."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from episodic_memory_codex.__main__ import main
if __name__ == '__main__':
    sys.exit(main())
