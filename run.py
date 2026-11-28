#!/usr/bin/env python
"""Lance StarCommand.

Exemples :
    python run.py
    python run.py --port 8090 --telemetry-port 15000
    python run.py --data-dir D:\\starcommand-data
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from starcommand.main import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
