"""Validation rules and record classification."""

# One clear message per rule. The summary counts these messages, so keeping
# them in one dictionary prevents spelling differences between files.
RULES = {
    "id_positive": "Product ID must be a positive integer",
    "id_unique": "Product ID must be unique",
    "title_present": "Product title must not be missing or empty",
    "price_valid": "Product price must be a non-negative number",
    "rating_range": "Product rating must be between 0 and 5",
    "stock_valid": "Product stock must be a non-negative integer",
}


def is_integer(value):
    """Return True only for real integers, not booleans.

    In Python, True and False are technically integers. This helper rejects
    them because a boolean is not a valid product ID or stock value.
    """
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value):
    """Return True only for int/float values, not booleans."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def get_positive_id(record):
    """Return the ID when it is a positive integer, otherwise None."""
    product_id = record.get("id")
    if is_integer(product_id) and product_id > 0:
        return product_id
    return None


def check_id(record):
    """Check that the product ID is a positive integer."""
    if get_positive_id(record) is None:
        return [RULES["id_positive"]]
    return []


def check_unique_id(record, seen_ids):
    """Check that the product ID has not appeared before.

    The set is updated only when the ID itself is valid. If the ID is invalid,
    check_id() already reports it, so there is nothing useful to add to the set.
    """
    product_id = get_positive_id(record)
    if product_id is None:
        return []

    if product_id in seen_ids:
        return [RULES["id_unique"]]

    seen_ids.add(product_id)
    return []


def check_title(record):
    """Check that the title is a non-empty string."""
    title = record.get("title")
    if not isinstance(title, str) or not title.strip():
        return [RULES["title_present"]]
    return []


def check_price(record):
    """Check that the price is numeric and non-negative."""
    price = record.get("price")

    # "not price >= 0" is used instead of "price < 0" because it also
    # rejects NaN, since every comparison with NaN is False.
    if not is_number(price) or not price >= 0:
        return [RULES["price_valid"]]
    return []


def check_rating(record):
    """Check that the rating is between 0 and 5 (inclusive)."""
    rating = record.get("rating")
    if not is_number(rating) or not (0 <= rating <= 5):
        return [RULES["rating_range"]]
    return []


def check_stock(record):
    """Check that the stock is a non-negative integer."""
    stock = record.get("stock")
    if not is_integer(stock) or stock < 0:
        return [RULES["stock_valid"]]
    return []


def validate_record(record, seen_ids):
    """Return a list of every rule message that the record fails.

    All checks run, so the list can contain more than one error.
    """
    errors = []
    errors.extend(check_id(record))
    errors.extend(check_unique_id(record, seen_ids))
    errors.extend(check_title(record))
    errors.extend(check_price(record))
    errors.extend(check_rating(record))
    errors.extend(check_stock(record))
    return errors


def validate_records(records):
    """Split records into (good_records, bad_records).

    A good record passes every rule. A bad record is stored with the original
    record and the list of reasons it failed. Records are never modified.
    """
    good_records = []
    bad_records = []
    seen_ids = set()

    for record in records:
        errors = validate_record(record, seen_ids)
        if errors:
            bad_records.append({"record": record, "errors": errors})
        else:
            good_records.append(record)

    return good_records, bad_records


def count_rejections_by_rule(bad_records):
    """Count how many bad records fail each validation rule."""
    counts = {rule: 0 for rule in RULES}

    for bad_record in bad_records:
        for rule, message in RULES.items():
            if message in bad_record["errors"]:
                counts[rule] += 1

    return counts
