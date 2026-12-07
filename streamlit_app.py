"""Streamlit dashboard for the API data validation outputs.

Run from the project root:

    streamlit run streamlit_app.py

The dashboard reads the JSON files written by main.py. It does not call the
API and it never changes the output files.
"""

import json
from datetime import datetime

import pandas as pd
import streamlit as st

from config import (
    API_URL,
    BAD_RECORDS_FILE,
    DATA_DIR,
    GOOD_RECORDS_FILE,
    RAW_RECORDS_FILE,
)
from src.validator import RULES, count_rejections_by_rule, validate_records


TABLE_FIELDS = ["id", "title", "category", "brand", "price", "rating", "stock"]


def load_json(path):
    """Load a JSON file and return (data, error_message)."""
    if not path.exists():
        return None, f"Missing file: {path}"

    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, ValueError) as error:
        return None, f"Could not read {path}: {error}"


def build_dataframe(records):
    """Turn a list of records into a pandas DataFrame for display."""
    dataframe = pd.DataFrame(records)
    if "brand" in dataframe.columns:
        dataframe["brand_display"] = dataframe["brand"].fillna("Unknown")
    else:
        dataframe["brand_display"] = "Unknown"
    return dataframe


def field_quality(records):
    """Describe presence, explicit nulls, and types for every field."""
    total = len(records)
    all_fields = set()
    for record in records:
        all_fields.update(record.keys())

    rows = []
    for field in sorted(all_fields):
        present = sum(1 for record in records if field in record)
        explicit_nulls = sum(
            1
            for record in records
            if field in record and record[field] is None
        )
        types = sorted(
            {
                type(record[field]).__name__
                for record in records
                if field in record and record[field] is not None
            }
        )
        rows.append(
            {
                "field": field,
                "present": present,
                "missing": total - present,
                "null": explicit_nulls,
                "types": ", ".join(types),
            }
        )

    return pd.DataFrame(rows)


def histogram(dataframe, column, bins):
    """Return a two-column DataFrame of value ranges and counts."""
    grouped = pd.cut(dataframe[column], bins=bins, include_lowest=True)
    counts = grouped.value_counts().sort_index()
    return pd.DataFrame(
        {
            "range": [str(interval) for interval in counts.index],
            "count": counts.values,
        }
    )


def make_demo_record(id, title, price, rating, stock):
    """Create one hand-made demo record."""
    return {
        "id": id,
        "title": title,
        "price": price,
        "rating": rating,
        "stock": stock,
        "category": "Demo",
        "brand": "DemoBrand",
    }


def demo_records():
    """Return hand-made records for demonstrating the validation rules."""
    return [
        make_demo_record(101, "", 19.99, 4.2, 10),
        make_demo_record(102, "Negative price", -5, 4.0, 10),
        make_demo_record(103, "Rating too high", 10, 5.5, 10),
        make_demo_record(104, "Negative stock", 10, 4.0, -1),
        make_demo_record(105, "String price", "9.99", 4.0, 10),
        make_demo_record(True, "Boolean ID", 10, 4.0, 10),
        make_demo_record(106, "Duplicate A", 10, 4.0, 10),
        make_demo_record(106, "Duplicate B", 10, 4.0, 10),
    ]


def show_overview(raw_df, good_df, bad_records):
    """Show the main metrics and charts."""
    st.subheader("Validation overview")

    total = len(raw_df)
    valid = len(good_df)
    invalid = len(bad_records)
    pass_rate = valid / total if total else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total records", total)
    col2.metric("Valid records", valid)
    col3.metric("Invalid records", invalid)
    col4.metric("Pass rate", f"{pass_rate:.0%}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Rejections by rule (real data)")
        rule_counts = count_rejections_by_rule(bad_records)
        rule_df = pd.DataFrame(
            {
                "rule": list(RULES.keys()),
                "rejections": [rule_counts[key] for key in RULES],
            }
        )
        st.bar_chart(rule_df, x="rule", y="rejections")

        if invalid == 0:
            st.info(
                "The real dataset has 0 invalid records, so every bar is zero. "
                "Open the 'Invalid records' tab for a labeled demo of the rules."
            )

        with st.expander("What do the rule keys mean?"):
            for key, message in RULES.items():
                st.write(f"**{key}**: {message}")

    with right:
        st.subheader("Products by category (top 10)")
        if "category" in good_df.columns and not good_df.empty:
            category_counts = (
                good_df["category"].value_counts().head(10).reset_index()
            )
            category_counts.columns = ["category", "count"]
            st.bar_chart(category_counts, x="category", y="count")
        else:
            st.info("No category data available.")

    left, right = st.columns(2)

    with left:
        st.subheader("Top brands (top 10)")
        if "brand_display" in good_df.columns and not good_df.empty:
            brand_counts = (
                good_df["brand_display"].value_counts().head(10).reset_index()
            )
            brand_counts.columns = ["brand", "count"]
            st.bar_chart(brand_counts, x="brand", y="count")
        else:
            st.info("No brand data available.")

    with right:
        st.subheader("Price distribution")
        if "price" in good_df.columns and not good_df.empty:
            st.bar_chart(
                histogram(good_df, "price", 10),
                x="range",
                y="count",
            )
        else:
            st.info("No price data available.")

    left, right = st.columns(2)

    with left:
        st.subheader("Rating distribution")
        if "rating" in good_df.columns and not good_df.empty:
            st.bar_chart(
                histogram(good_df, "rating", [0, 1, 2, 3, 4, 5]),
                x="range",
                y="count",
            )
        else:
            st.info("No rating data available.")

    with right:
        st.subheader("Price vs rating")
        if {"price", "rating"}.issubset(good_df.columns) and not good_df.empty:
            st.scatter_chart(good_df, x="price", y="rating")
        else:
            st.info("Not enough data for this chart.")


def show_products(good_df, good_records):
    """Show filters, a table, a CSV download, and a product inspector."""
    st.subheader("Explore valid products")

    if good_df.empty:
        st.info("No valid products to show.")
        return

    category_options = sorted(good_df["category"].dropna().unique().tolist())
    brand_options = sorted(good_df["brand_display"].dropna().unique().tolist())

    col1, col2, col3 = st.columns(3)
    categories = col1.multiselect(
        "Category",
        category_options,
        default=category_options,
    )
    brands = col2.multiselect(
        "Brand",
        brand_options,
        default=brand_options,
    )
    in_stock_only = col3.checkbox("In stock only", value=False)

    price_min = float(good_df["price"].min())
    price_max = float(good_df["price"].max())
    rating_min = float(good_df["rating"].min())
    rating_max = float(good_df["rating"].max())

    col1, col2 = st.columns(2)
    price_range = col1.slider(
        "Price range",
        min_value=price_min,
        max_value=price_max,
        value=(price_min, price_max),
        step=0.01,
    )
    rating_range = col2.slider(
        "Rating range",
        min_value=0.0,
        max_value=5.0,
        value=(rating_min, rating_max),
        step=0.1,
    )

    filtered = good_df[
        good_df["category"].isin(categories)
        & good_df["brand_display"].isin(brands)
        & good_df["price"].between(price_range[0], price_range[1])
        & good_df["rating"].between(rating_range[0], rating_range[1])
    ]

    if in_stock_only:
        filtered = filtered[filtered["stock"] > 0]

    st.caption(f"Showing {len(filtered)} of {len(good_df)} valid products.")

    if filtered.empty:
        st.warning("No products match these filters.")
        return

    col1, col2, col3 = st.columns(3)
    col1.metric("Filtered products", len(filtered))
    col2.metric("Average price", f"${filtered['price'].mean():,.2f}")
    col3.metric("Average rating", f"{filtered['rating'].mean():.2f} / 5")

    table_columns = [
        column for column in TABLE_FIELDS if column in filtered.columns
    ]
    display_table = filtered[table_columns].sort_values("id")
    st.dataframe(display_table, width="stretch", hide_index=True)

    csv_data = display_table.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered products as CSV",
        data=csv_data,
        file_name="filtered_products.csv",
        mime="text/csv",
    )

    st.subheader("Inspect one product")
    selected_id = st.selectbox(
        "Product ID",
        display_table["id"].sort_values().tolist(),
    )
    selected_record = next(
        record
        for record in good_records
        if record.get("id") == selected_id
    )
    st.json(selected_record)


def show_invalid(bad_records):
    """Show real invalid records and a clearly labeled manual demo."""
    st.subheader("Real invalid records")

    if not bad_records:
        st.success(
            "The real dataset has 0 invalid records. "
            "Every record passed all six validation rules."
        )
    else:
        rows = []
        for item in bad_records:
            record = item["record"]
            rows.append(
                {
                    "id": str(record.get("id")),
                    "title": record.get("title"),
                    "errors": " | ".join(item["errors"]),
                }
            )
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)

    st.divider()
    st.subheader("Demo: manual invalid records")
    st.caption(
        "These records are hand-made for teaching. They are not from the API "
        "and are never written to the output files."
    )

    demo = demo_records()
    demo_good, demo_bad = validate_records(demo)
    demo_counts = count_rejections_by_rule(demo_bad)

    col1, col2 = st.columns(2)
    col1.metric("Demo valid records", len(demo_good))
    col2.metric("Demo invalid records", len(demo_bad))

    rule_df = pd.DataFrame(
        {
            "rule": list(RULES.keys()),
            "rejections": [demo_counts[key] for key in RULES],
        }
    )
    st.bar_chart(rule_df, x="rule", y="rejections")

    demo_rows = []
    for item in demo_bad:
        record = item["record"]
        # The demo intentionally contains mixed types (for example, True as
        # an ID and "9.99" as a price). Convert display values to strings so
        # the table renders consistently.
        demo_rows.append(
            {
                "id": str(record.get("id")),
                "title": record.get("title"),
                "price": str(record.get("price")),
                "rating": str(record.get("rating")),
                "stock": str(record.get("stock")),
                "errors": " | ".join(item["errors"]),
            }
        )
    st.dataframe(pd.DataFrame(demo_rows), width="stretch", hide_index=True)

    with st.expander("See the raw bad-record structure"):
        st.json(demo_bad)


def show_quality(raw_records):
    """Show field completeness and the data-quality observations."""
    st.subheader("Field quality")

    if not raw_records:
        st.info("No records available.")
        return

    quality = field_quality(raw_records)
    st.dataframe(quality, width="stretch", hide_index=True)

    st.subheader("Observations")
    observations = []

    brand_missing = sum(
        1 for record in raw_records if "brand" not in record
    )
    if brand_missing:
        observations.append(
            f"'brand' is missing from {brand_missing} of {len(raw_records)} "
            "records. It is optional and is not a validation rule."
        )

    mixed_fields = [
        f"{row.field} ({row.types})"
        for row in quality.itertuples()
        if "," in row.types
    ]
    if mixed_fields:
        observations.append(
            "Fields with multiple types: " + ", ".join(mixed_fields) + "."
        )

    nested_fields = [
        row.field
        for row in quality.itertuples()
        if "dict" in row.types or "list" in row.types
    ]
    if nested_fields:
        observations.append(
            "Nested fields: "
            + ", ".join(nested_fields)
            + ". The validation rules check top-level fields only."
        )

    non_ascii = sum(
        1
        for record in raw_records
        if any(
            ord(character) > 127
            for character in json.dumps(record, ensure_ascii=False)
        )
    )
    observations.append(
        f"{non_ascii} records contain non-ASCII characters. Output files are "
        "UTF-8; the console inspector escapes them for Windows compatibility."
    )

    st.markdown("\n".join(f"- {observation}" for observation in observations))


def main():
    """Build the Streamlit page."""
    st.set_page_config(
        page_title="API Data Validation Dashboard",
        layout="wide",
    )

    st.title("API Data Validation Dashboard")
    st.caption(
        "DummyJSON products | validation results loaded from data/*.json"
    )

    raw_records, raw_error = load_json(RAW_RECORDS_FILE)
    good_records, good_error = load_json(GOOD_RECORDS_FILE)
    bad_records, bad_error = load_json(BAD_RECORDS_FILE)

    st.sidebar.header("Data source")
    st.sidebar.code(API_URL, language="text")
    st.sidebar.caption(f"Data folder: {DATA_DIR}")

    for path in (RAW_RECORDS_FILE, GOOD_RECORDS_FILE, BAD_RECORDS_FILE):
        if path.exists():
            try:
                modified = datetime.fromtimestamp(path.stat().st_mtime)
            except OSError:
                continue
            st.sidebar.caption(
                f"{path.name}: {modified:%Y-%m-%d %H:%M}"
            )

    if st.sidebar.button("Reload data"):
        st.rerun()

    if raw_error or good_error or bad_error:
        st.error("Could not load the pipeline output files.")
        for error in (raw_error, good_error, bad_error):
            if error:
                st.write(f"- {error}")
        st.write("Run the pipeline first, then reload this page:")
        st.code("python main.py", language="powershell")
        st.stop()

    raw_df = build_dataframe(raw_records)
    good_df = build_dataframe(good_records)

    overview_tab, products_tab, invalid_tab, quality_tab = st.tabs(
        [
            "Overview",
            "Valid products",
            "Invalid records",
            "Data quality",
        ]
    )

    with overview_tab:
        show_overview(raw_df, good_df, bad_records)

    with products_tab:
        show_products(good_df, good_records)

    with invalid_tab:
        show_invalid(bad_records)

    with quality_tab:
        show_quality(raw_records)


if __name__ == "__main__":
    main()
