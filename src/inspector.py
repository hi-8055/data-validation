"""Display basic information about the fetched records."""

import json

SAMPLE_COUNT = 2


def inspect_records(records):
    """Print a beginner-friendly inspection report for the records."""
    print("\n=== DATA INSPECTION ===")
    print(f"Total records: {len(records)}")

    if not records:
        print("No records to inspect.")
        return

    # Collect every field name, even fields that appear in only some records.
    field_names = set()
    for record in records:
        field_names.update(record.keys())
    field_names = sorted(field_names)

    print("\nField names:")
    print("  " + ", ".join(field_names))

    print("\nField types, missing counts, and null counts:")
    for field in field_names:
        type_counts = {}
        missing_count = 0
        null_count = 0

        for record in records:
            if field not in record:
                missing_count += 1
                continue

            value = record[field]
            if value is None:
                null_count += 1

            type_name = type(value).__name__
            type_counts[type_name] = type_counts.get(type_name, 0) + 1

        type_text = ", ".join(
            f"{type_name}={count}"
            for type_name, count in sorted(type_counts.items())
        )
        print(
            f"  {field}: {type_text}; "
            f"missing={missing_count}; null={null_count}"
        )

    print(f"\nSample records (first {SAMPLE_COUNT}):")
    for index, record in enumerate(records[:SAMPLE_COUNT], start=1):
        print(f"\n--- Sample {index} ---")
        # ensure_ascii=True keeps the Windows cp1252 console safe.
        print(json.dumps(record, indent=2, ensure_ascii=True))

    print("\nPossible data-quality observations:")
    observations = []

    for field in field_names:
        missing_count = sum(
            1 for record in records if field not in record
        )
        null_count = sum(
            1 for record in records
            if field in record and record[field] is None
        )
        types_present = {
            type(record[field]).__name__
            for record in records
            if field in record and record[field] is not None
        }

        if missing_count:
            observations.append(
                f"'{field}' is missing from {missing_count} record(s); "
                "do not assume it is always present."
            )
        if null_count:
            observations.append(
                f"'{field}' is null in {null_count} record(s)."
            )
        if len(types_present) > 1:
            type_list = ", ".join(sorted(types_present))
            observations.append(
                f"'{field}' has multiple types ({type_list})."
            )

    if observations:
        for observation in observations:
            print(f"  - {observation}")
    else:
        print("  No missing fields, nulls, or mixed types detected.")

    # flush=True makes the report appear before later log messages
    # when the output is redirected to a file.
    print(
        "\nNote: nested object/list fields are shown by container type only; "
        "the validation rules check top-level fields.",
        flush=True,
    )
