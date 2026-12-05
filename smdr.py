"""Run SMDR Collector Lite.

    python smdr.py --port 5000 --filename smdr.csv
"""

import sys

from smdr_lite.cli import main

if __name__ == "__main__":
    sys.exit(main())
