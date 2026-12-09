"""Installed-package entry point with the same lifetime lease as the source launcher."""
import sys

from .__main__ import main
from .coordination import launcher_main


if __name__ == '__main__':
    sys.exit(launcher_main(main))
