import re

from pathlib import Path
from typing import Any

from openpyxl import load_workbook


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

PRODUCTS_FILE = DATA_DIR / "products.xlsx"
CART_FILE = DATA_DIR / "cart.xlsx"
FAQ_FILE = DATA_DIR / "faq.txt"


# --------------------------------------------------
# COMMON HELPERS
# --------------------------------------------------

def validate_data_files():
    """Check whether all required business data files exist."""

    required_files = [PRODUCTS_FILE, CART_FILE, FAQ_FILE]

    for file_path in required_files:
        if not file_path.exists():
            raise FileNotFoundError(
                f"Required file not found: {file_path}"
            )


def get_product_records():
    """Read product information from the Excel catalogue."""

    validate_data_files()

    workbook = load_workbook(
        PRODUCTS_FILE,
        read_only=True,
        data_only=True
    )

    try:
        worksheet = workbook["Products"]
        rows = worksheet.iter_rows(values_only=True)
        headers = next(rows)

        return [
            dict(zip(headers, row))
            for row in rows
            if row[0] is not None
        ]

    finally:
        workbook.close()


def get_cart_records():
    """Read all existing cart records."""

    validate_data_files()

    workbook = load_workbook(
        CART_FILE,
        read_only=True,
        data_only=True
    )

    try:
        worksheet = workbook["Cart"]
        rows = worksheet.iter_rows(values_only=True)
        headers = next(rows)

        return [
            dict(zip(headers, row))
            for row in rows
            if row[0] is not None
        ]

    finally:
        workbook.close()


def find_product(product_id: str):
    """Find a product using its unique product ID."""

    product_id = product_id.strip().upper()

    for product in get_product_records():
        if str(product["product_id"]).upper() == product_id:
            return product

    return None


def save_cart_records(records):
    """Save cart records into the Excel workbook."""

    workbook = load_workbook(CART_FILE)

    try:
        worksheet = workbook["Cart"]
        worksheet.delete_rows(2, worksheet.max_row)

        for record in records:
            worksheet.append([
                record["customer_id"],
                record["product_id"],
                record["product_name"],
                record["quantity"],
                record["unit_price_inr"],
                record["line_total_inr"]
            ])

        workbook.save(CART_FILE)

    finally:
        workbook.close()


def format_product(product):
    """Convert an Excel product record into a response dictionary."""

    return {
        "product_id": product["product_id"],
        "product_name": product["product_name"],
        "category": product["category"],
        "description": product["description"],
        "price_inr": float(product["unit_price_inr"]),
        "available_stock": int(product["stock_quantity"])
    }


# --------------------------------------------------
# TOOL 1: PRODUCT SEARCH
# --------------------------------------------------

def search_products(query: str) -> dict[str, Any]:
    """
    Search the catalogue.

    Catalogue-wide requests return all active products.
    Specific requests use flexible keyword matching.
    """

    if not query or not query.strip():
        return {
            "success": False,
            "message": "Please provide a product search term."
        }

    query_lower = query.lower().strip()

    # Words that indicate a request for the complete catalogue
    catalogue_phrases = [
        "all products",
        "available products",
        "list products",
        "show products",
        "display products",
        "product catalogue",
        "product catalog",
        "entire catalogue",
        "entire catalog",
        "all items",
        "available items",
        "show everything",
        "what products",
        "which products",
    ]

    show_all = any(
        phrase in query_lower
        for phrase in catalogue_phrases
    )

    products = get_product_records()

    active_products = [
        product
        for product in products
        if product["is_active"] is True
        or str(product["is_active"]).lower() == "true"
        or product["is_active"] == 1
    ]

    if show_all:
        results = [
            format_product(product)
            for product in active_products
        ]

        return {
            "success": True,
            "query": query,
            "results_count": len(results),
            "products": results,
            "message": (
                f"Found {len(results)} active product(s) "
                "in the NovaTech catalogue."
            )
        }

    # Remove common conversational words for specific searches
    stop_words = {
        "show", "me", "all", "the", "a", "an",
        "available", "products", "product",
        "items", "item", "list", "display",
        "find", "search", "get", "please",
        "with", "their", "names", "name",
        "prices", "price", "stock", "quantities",
        "quantity", "and", "what", "are", "is",
        "do", "you", "have", "for", "in",
    }

    search_terms = [
        word.strip("?!.,:")
        for word in query_lower.split()
        if word.strip("?!.,:") not in stop_words
    ]

    if not search_terms:
        results = [
            format_product(product)
            for product in active_products
        ]
    else:
        results = []

        for product in active_products:

            searchable_text = " ".join([
                str(product["product_name"]),
                str(product["category"]),
                str(product["description"])
            ]).lower()

            # Match if at least one meaningful search term is found
            if any(
                term in searchable_text
                for term in search_terms
            ):
                results.append(format_product(product))

    return {
        "success": True,
        "query": query,
        "results_count": len(results),
        "products": results,
        "message": (
            f"Found {len(results)} matching product(s)."
            if results
            else "No matching products found."
        )
    }


# --------------------------------------------------
# TOOL 2: PRODUCT DETAILS
# --------------------------------------------------

def get_product_details(product_id: str) -> dict[str, Any]:
    """Retrieve complete information about a product."""

    product = find_product(product_id)

    if not product:
        return {
            "success": False,
            "message": f"Product {product_id} was not found."
        }

    if not product["is_active"]:
        return {
            "success": False,
            "message": "This product is currently unavailable."
        }

    return {
        "success": True,
        "product": format_product(product)
    }


# --------------------------------------------------
# TOOL 3: ADD PRODUCT TO CART
# --------------------------------------------------

def add_to_cart(
    customer_id: str,
    product_id: str,
    quantity: int,
    customer_confirmed: bool = False
) -> dict[str, Any]:
    """
    Add a product to a customer's cart.

    Requires explicit customer confirmation.
    Repeated additions are consolidated.
    Stock is validated but not deducted.
    """

    if not customer_id or not customer_id.strip():
        return {
            "success": False,
            "message": "Customer ID is required."
        }

    if not isinstance(quantity, int) or isinstance(quantity, bool):
        return {
            "success": False,
            "message": "Quantity must be a whole number."
        }

    if quantity <= 0:
        return {
            "success": False,
            "message": "Quantity must be greater than zero."
        }

    if customer_confirmed is not True:
        return {
            "success": False,
            "message": (
                "Customer confirmation is required before "
                "adding a product to the cart."
            )
        }

    product = find_product(product_id)

    if not product:
        return {
            "success": False,
            "message": f"Product {product_id} was not found."
        }

    if not product["is_active"]:
        return {
            "success": False,
            "message": "This product is currently unavailable."
        }

    available_stock = int(product["stock_quantity"])

    if available_stock <= 0:
        return {
            "success": False,
            "message": "This product is out of stock."
        }

    records = get_cart_records()

    customer_id = customer_id.strip()
    product_id = product_id.strip().upper()

    existing_record = None

    for record in records:
        if (
            str(record["customer_id"]) == customer_id
            and str(record["product_id"]).upper() == product_id
        ):
            existing_record = record
            break

    existing_quantity = (
        int(existing_record["quantity"])
        if existing_record
        else 0
    )

    requested_total = existing_quantity + quantity

    if requested_total > available_stock:
        return {
            "success": False,
            "message": (
                f"Insufficient stock. Available stock: "
                f"{available_stock}. "
                f"Already in cart: {existing_quantity}. "
                f"Additional quantity requested: {quantity}."
            )
        }

    unit_price = float(product["unit_price_inr"])

    if existing_record:
        existing_record["quantity"] = requested_total
        existing_record["line_total_inr"] = (
            requested_total * unit_price
        )
    else:
        records.append({
            "customer_id": customer_id,
            "product_id": product_id,
            "product_name": product["product_name"],
            "quantity": quantity,
            "unit_price_inr": unit_price,
            "line_total_inr": quantity * unit_price
        })

    save_cart_records(records)

    return {
        "success": True,
        "message": "Product successfully added to cart.",
        "customer_id": customer_id,
        "product_id": product_id,
        "product_name": product["product_name"],
        "quantity_in_cart": requested_total,
        "unit_price_inr": unit_price,
        "line_total_inr": requested_total * unit_price
    }


# --------------------------------------------------
# TOOL 4: CART SUMMARY
# --------------------------------------------------

def get_cart_summary(customer_id: str) -> dict[str, Any]:
    """Retrieve a customer's cart and calculate its total."""

    if not customer_id or not customer_id.strip():
        return {
            "success": False,
            "message": "Customer ID is required."
        }

    customer_id = customer_id.strip()
    records = get_cart_records()

    customer_cart = [
        record
        for record in records
        if str(record["customer_id"]) == customer_id
    ]

    if not customer_cart:
        return {
            "success": True,
            "customer_id": customer_id,
            "items": [],
            "total_items": 0,
            "grand_total_inr": 0.0,
            "message": "Your shopping cart is empty."
        }

    items = []
    grand_total = 0.0
    total_quantity = 0

    for record in customer_cart:

        quantity = int(record["quantity"])
        unit_price = float(record["unit_price_inr"])
        line_total = quantity * unit_price

        items.append({
            "product_id": record["product_id"],
            "product_name": record["product_name"],
            "quantity": quantity,
            "unit_price_inr": unit_price,
            "line_total_inr": line_total
        })

        total_quantity += quantity
        grand_total += line_total

    return {
        "success": True,
        "customer_id": customer_id,
        "items": items,
        "total_items": total_quantity,
        "unique_products": len(items),
        "grand_total_inr": round(grand_total, 2),
        "message": "Cart summary generated successfully."
    }


# --------------------------------------------------
# TOOL 5: FAQ SEARCH
# --------------------------------------------------

def search_faq(query: str) -> dict[str, Any]:
    """
    Retrieve complete question-and-answer pairs from the approved FAQ.
    Never separate a question from its answer.
    """

    if not query or not query.strip():
        return {
            "success": False,
            "message": "Please provide a FAQ search question."
        }

    validate_data_files()
    faq_content = FAQ_FILE.read_text(encoding="utf-8")

    pattern = re.compile(
        r"(?ms)^Q:\s*(.*?)\n\s*A:\s*(.*?)"
        r"(?=^Q:|^\d+\.\s|^IMPORTANT INSTRUCTIONS:|\Z)"
    )

    entries = []

    for match in pattern.finditer(faq_content):
        question = " ".join(match.group(1).split())
        answer = " ".join(match.group(2).split())

        if question and answer:
            entries.append({
                "question": question,
                "answer": answer,
                "content": f"Q: {question}\nA: {answer}"
            })

    if not entries:
        return {
            "success": False,
            "matches_found": 0,
            "message": "No complete FAQ entries could be retrieved."
        }

    stop_words = {
        "what", "how", "can", "the", "is", "are",
        "do", "does", "did", "i", "my", "a", "an",
        "to", "for", "of", "and", "in", "on", "please",
        "me", "it", "your", "you", "nova", "novatech",
        "long", "take", "request"
    }

    query_terms = {
        word.lower()
        for word in re.findall(r"[a-zA-Z0-9]+", query)
        if word.lower() not in stop_words
    }

    if not query_terms:
        return {
            "success": False,
            "matches_found": 0,
            "message": "No meaningful FAQ search terms were provided."
        }

    ranked_entries = []

    for entry in entries:
        searchable_text = (
            entry["question"] + " " + entry["answer"]
        ).lower()

        score = sum(
            1 for term in query_terms
            if term in searchable_text
        )

        if score > 0:
            ranked_entries.append((score, entry["content"]))

    ranked_entries.sort(
        key=lambda item: item[0],
        reverse=True
    )

    matched_content = [
        content for score, content in ranked_entries[:5]
    ]

    if not matched_content:
        return {
            "success": False,
            "matches_found": 0,
            "source": "data/faq.txt",
            "message": "No relevant FAQ information was found."
        }

    return {
        "success": True,
        "matches_found": len(matched_content),
        "source": "data/faq.txt",
        "faq_content": matched_content,
        "message": "Complete FAQ question-and-answer entries retrieved."
    }


# BASIC DATA LAYER CHECK
# --------------------------------------------------

if __name__ == "__main__":

    validate_data_files()

    print("NOVATECH BUSINESS TOOLS")
    print("-----------------------")

    print("Product records:", len(get_product_records()))
    print("Cart records:", len(get_cart_records()))
    print("FAQ available:", FAQ_FILE.exists())

    print("\nSUCCESS: Business data files are accessible.")
