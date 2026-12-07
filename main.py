"""Run the API data validation pipeline."""

import logging

import config
from src.exporter import save_json
from src.extractor import fetch_products
from src.inspector import inspect_records
from src.validator import RULES, count_rejections_by_rule, validate_records


def print_summary(records, good_records, bad_records, rule_counts, file_results):
    """Print the final pipeline summary."""
    print("\n=== SUMMARY ===")
    print(f"Total records fetched: {len(records)}")
    print(f"Valid records: {len(good_records)}")
    print(f"Invalid records: {len(bad_records)}")

    print("\nRecords rejected by each validation rule:")
    for rule, message in RULES.items():
        print(f"  {message}: {rule_counts[rule]}")
    print("  (A record can be counted under more than one rule.)")

    print("\nOutput files:")
    for path, written in file_results:
        status = "written" if written else "FAILED"
        print(f"  {path} [{status}]")

    total_classified = len(good_records) + len(bad_records)
    # flush=True keeps the summary before any later log message when the
    # output is redirected to a file.
    print(
        f"\nCheck: valid + invalid = {total_classified} "
        f"(expected {len(records)})",
        flush=True,
    )


def main():
    """Run fetch -> inspect -> validate -> export -> summary."""
    logging.basicConfig(level=config.LOG_LEVEL, format=config.LOG_FORMAT)
    logging.info("Starting API data validation pipeline")

    try:
        records = fetch_products()
    except RuntimeError as error:
        logging.error("Pipeline stopped: %s", error)
        return 1

    inspect_records(records)

    good_records, bad_records = validate_records(records)

    # This should always be true because every record is classified exactly
    # once, but the check makes the requirement explicit.
    if len(good_records) + len(bad_records) != len(records):
        logging.error("Classification totals do not match the number of records")
        return 1

    logging.info(
        "Validation complete: %d valid, %d invalid",
        len(good_records),
        len(bad_records),
    )

    file_results = [
        (config.RAW_RECORDS_FILE, save_json(config.RAW_RECORDS_FILE, records)),
        (config.GOOD_RECORDS_FILE, save_json(config.GOOD_RECORDS_FILE, good_records)),
        (config.BAD_RECORDS_FILE, save_json(config.BAD_RECORDS_FILE, bad_records)),
    ]

    rule_counts = count_rejections_by_rule(bad_records)
    print_summary(records, good_records, bad_records, rule_counts, file_results)

    if not all(written for _, written in file_results):
        logging.error("One or more output files could not be written")
        return 1

    logging.info("Pipeline finished successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
