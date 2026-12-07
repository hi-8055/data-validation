"""Project settings and file paths.

Keeping these values in one file means the rest of the project does not need
to repeat URLs, timeouts, or file locations.
"""

import logging
from pathlib import Path

# The folder that contains this config.py file (the project root).
# Using __file__ makes the paths work even if the program is started
# from a different folder.
BASE_DIR = Path(__file__).resolve().parent

# API settings
API_URL = "https://dummyjson.com/products?limit=100"
REQUEST_TIMEOUT = 10  # seconds
MIN_RECORDS = 100

# Output paths
DATA_DIR = BASE_DIR / "data"
RAW_RECORDS_FILE = DATA_DIR / "raw_records.json"
GOOD_RECORDS_FILE = DATA_DIR / "good_records.json"
BAD_RECORDS_FILE = DATA_DIR / "bad_records.json"

# Logging settings
LOG_LEVEL = logging.INFO
LOG_FORMAT = "%(levelname)s: %(message)s"
