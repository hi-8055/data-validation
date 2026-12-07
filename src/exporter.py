"""Save records to JSON files."""

import json
import logging


def save_json(path, data):
    """Write data to a JSON file. Return True on success, False on failure.

    path.parent.mkdir(...) creates the data directory when it does not exist.
    exist_ok=True means it is safe to call this repeatedly.
    """
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")
    except OSError as error:
        logging.error("Could not write %s: %s", path, error)
        return False

    logging.info("Saved %s", path)
    return True
