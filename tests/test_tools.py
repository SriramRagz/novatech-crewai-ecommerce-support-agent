
import pytest

from tools import (
    search_products,
    get_product_details,
    add_to_cart,
    get_cart_summary,
    search_faq,
    save_cart_records,
)


@pytest.fixture(autouse=True)
def reset_cart():
    """Keep every test independent with an empty cart."""

    save_cart_records([])

    yield

    save_cart_records([])


def test_product_search():
    result = search_products("wireless")

    assert result["success"] is True
    assert result["results_count"] >= 1
    assert len(result["products"]) >= 1


def test_product_details():
    result = get_product_details("NT001")

    assert result["success"] is True
    assert result["product"]["product_name"] == (
        "NovaTech Wireless Headphones"
    )
    assert result["product"]["price_inr"] == 2499


def test_customer_confirmation_required():
    result = add_to_cart(
        customer_id="CUST001",
        product_id="NT001",
        quantity=2,
        customer_confirmed=False,
    )

    assert result["success"] is False
    assert "confirmation" in result["message"].lower()


def test_stock_validation():
    result = add_to_cart(
        customer_id="CUST001",
        product_id="NT001",
        quantity=6,
        customer_confirmed=True,
    )

    assert result["success"] is False
    assert "stock" in result["message"].lower()


def test_repeated_product_additions():
    first_addition = add_to_cart(
        customer_id="CUST001",
        product_id="NT001",
        quantity=2,
        customer_confirmed=True,
    )

    second_addition = add_to_cart(
        customer_id="CUST001",
        product_id="NT001",
        quantity=1,
        customer_confirmed=True,
    )

    assert first_addition["success"] is True
    assert second_addition["success"] is True
    assert second_addition["quantity_in_cart"] == 3


def test_cart_total_calculation():
    add_to_cart(
        customer_id="CUST001",
        product_id="NT001",
        quantity=2,
        customer_confirmed=True,
    )

    result = get_cart_summary("CUST001")

    assert result["success"] is True
    assert result["total_items"] == 2
    assert result["unique_products"] == 1
    assert result["grand_total_inr"] == 4998


def test_faq_retrieval():
    result = search_faq("delivery")

    assert result["success"] is True
    assert result["matches_found"] > 0
    assert len(result["faq_content"]) > 0
