"""Fetch product records from the public API."""

import logging

import requests

from config import API_URL, MIN_RECORDS, REQUEST_TIMEOUT


def fetch_products():
    """Download and return the list of product records from the API."""
    logging.info("Fetching products from %s", API_URL)

    # Step 1: make the HTTP request.
    # RequestException covers connection errors, timeouts, and HTTP errors
    # such as 404 or 500.
    try:
        response = requests.get(API_URL, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
    except requests.RequestException as error:
        logging.error("Could not fetch data from the API: %s", error)
        raise RuntimeError("API request failed") from error

    # Step 2: parse the response body as JSON.
    # A response that is not valid JSON raises ValueError.
    try:
        data = response.json()
    except ValueError as error:
        logging.error("The API response was not valid JSON: %s", error)
        raise RuntimeError("API returned invalid JSON") from error

    # Step 3: check the shape of the response before using it.
    if not isinstance(data, dict):
        raise RuntimeError("API response is not a JSON object")

    products = data.get("products")
    if not isinstance(products, list):
        raise RuntimeError("API response does not contain a 'products' list")

    if len(products) < MIN_RECORDS:
        raise RuntimeError(
            f"Expected at least {MIN_RECORDS} records, "
            f"but received {len(products)}"
        )

    if not all(isinstance(record, dict) for record in products):
        raise RuntimeError("At least one product record is not a JSON object")

    logging.info("Fetched %d product records", len(products))
    return products
