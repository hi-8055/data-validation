"""Manual tests for the validation rules.

These records are created by hand. They are separate from the real API data,
so the real dataset is never altered to produce failures.

Run from the project root:
    python test_validator.py
"""

import json

from src.validator import RULES, validate_records


def make_record(id=1, title="Test Product", price=9.99, rating=4.5, stock=10):
    """Create a valid product record with optional overrides."""
    return {
        "id": id,
        "title": title,
        "price": price,
        "rating": rating,
        "stock": stock,
    }


def test_valid_record():
    good, bad = validate_records([make_record()])
    assert len(good) == 1
    assert len(bad) == 0


def test_boundary_values():
    first = make_record(id=1, price=0, rating=0, stock=0)
    second = make_record(id=2, rating=5)
    good, bad = validate_records([first, second])
    assert len(good) == 2
    assert len(bad) == 0


def test_missing_required_fields():
    record = {"title": "Only a title"}
    good, bad = validate_records([record])
    assert len(good) == 0
    assert len(bad) == 1
    errors = bad[0]["errors"]
    assert RULES["id_positive"] in errors
    assert RULES["price_valid"] in errors
    assert RULES["rating_range"] in errors
    assert RULES["stock_valid"] in errors
    assert RULES["title_present"] not in errors


def test_missing_title():
    good, bad = validate_records([make_record(title=None)])
    assert len(bad) == 1
    assert RULES["title_present"] in bad[0]["errors"]


def test_whitespace_title():
    good, bad = validate_records([make_record(title="   ")])
    assert len(bad) == 1
    assert RULES["title_present"] in bad[0]["errors"]


def test_negative_price():
    good, bad = validate_records([make_record(price=-0.01)])
    assert len(bad) == 1
    assert RULES["price_valid"] in bad[0]["errors"]


def test_price_as_string():
    good, bad = validate_records([make_record(price="9.99")])
    assert len(bad) == 1
    assert RULES["price_valid"] in bad[0]["errors"]


def test_booleans_are_not_numbers():
    record = make_record(id=True, price=True, rating=True, stock=True)
    good, bad = validate_records([record])
    assert len(bad) == 1
    errors = bad[0]["errors"]
    assert RULES["id_positive"] in errors
    assert RULES["price_valid"] in errors
    assert RULES["rating_range"] in errors
    assert RULES["stock_valid"] in errors


def test_rating_above_five():
    good, bad = validate_records([make_record(rating=5.01)])
    assert len(bad) == 1
    assert RULES["rating_range"] in bad[0]["errors"]


def test_negative_stock():
    good, bad = validate_records([make_record(stock=-1)])
    assert len(bad) == 1
    assert RULES["stock_valid"] in bad[0]["errors"]


def test_float_stock():
    good, bad = validate_records([make_record(stock=5.0)])
    assert len(bad) == 1
    assert RULES["stock_valid"] in bad[0]["errors"]


def test_string_id():
    good, bad = validate_records([make_record(id="1")])
    assert len(bad) == 1
    assert RULES["id_positive"] in bad[0]["errors"]


def test_duplicate_ids():
    good, bad = validate_records([make_record(), make_record()])
    assert len(good) == 1
    assert len(bad) == 1
    assert RULES["id_unique"] in bad[0]["errors"]


def test_duplicate_when_first_record_has_other_error():
    first = make_record(title="")
    second = make_record()
    good, bad = validate_records([first, second])
    assert len(good) == 0
    assert len(bad) == 2
    assert RULES["id_unique"] in bad[1]["errors"]


def test_multiple_errors_are_collected():
    record = make_record(id=-1, title="", price=-5, rating=6, stock=-1)
    good, bad = validate_records([record])
    assert len(bad) == 1
    errors = bad[0]["errors"]
    assert len(errors) == 5
    assert RULES["id_positive"] in errors
    assert RULES["title_present"] in errors
    assert RULES["price_valid"] in errors
    assert RULES["rating_range"] in errors
    assert RULES["stock_valid"] in errors


def test_optional_field_is_not_required():
    record = make_record()
    record["brand"] = None
    good, bad = validate_records([record])
    assert len(good) == 1
    assert len(bad) == 0


def test_original_record_is_not_modified():
    record = make_record()
    before = json.loads(json.dumps(record))
    validate_records([record])
    assert record == before


def run_all_tests():
    tests = [
        test_valid_record,
        test_boundary_values,
        test_missing_required_fields,
        test_missing_title,
        test_whitespace_title,
        test_negative_price,
        test_price_as_string,
        test_booleans_are_not_numbers,
        test_rating_above_five,
        test_negative_stock,
        test_float_stock,
        test_string_id,
        test_duplicate_ids,
        test_duplicate_when_first_record_has_other_error,
        test_multiple_errors_are_collected,
        test_optional_field_is_not_required,
        test_original_record_is_not_modified,
    ]

    for test in tests:
        test()
        print(f"PASS: {test.__name__}")

    print(f"\nAll {len(tests)} tests passed.")


if __name__ == "__main__":
    run_all_tests()
