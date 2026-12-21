"""Entry point for ``python -m xml_to_json``."""
import sys

from .xml_to_json import main

if __name__ == "__main__":
    sys.exit(main() or 0)
