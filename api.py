
import json
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from crew import process_customer_request
from tools import search_products, add_to_cart, get_cart_summary


BASE_DIR = Path(__file__).resolve().parent
PENDING_FILE = BASE_DIR / "data" / "pending_confirmations.json"

SEARCH_STOP_WORDS = {
    "show", "novatech", "me", "available", "find", "search", "looking",
    "for", "do", "you", "have", "want", "to", "add", "my",
    "cart", "please", "can", "i", "get", "buy", "need",
    "product", "products", "the", "a", "an", "is", "are",
    "what", "tell", "about", "details", "of", "some",
    "any", "display", "list", "give", "one", "two",
    "three", "four", "five", "units", "pieces",
    "all", "their", "names", "name", "prices", "price",
    "stock", "quantities", "quantity", "with", "and",
    "currently", "now", "catalogue", "catalog", "inventory",
}

app = FastAPI(
    title="NovaTech Ecommerce Support API",
    description="API for the NovaTech CrewAI customer support assistant",
    version="1.2.0",
)


class CustomerRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class CustomerResponse(BaseModel):
    customer_id: str
    response: str


def load_pending():
    if not PENDING_FILE.exists():
        return {}

    try:
        return json.loads(PENDING_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as error:
        raise RuntimeError(
            "Pending confirmation file could not be read."
        ) from error


def save_pending(data):
    PENDING_FILE.parent.mkdir(parents=True, exist_ok=True)

    temporary_file = PENDING_FILE.with_suffix(".tmp")
    temporary_file.write_text(
        json.dumps(data, indent=4),
        encoding="utf-8",
    )
    temporary_file.replace(PENDING_FILE)


def normalize_search_query(message):
    words = re.findall(r"[a-zA-Z0-9]+", message.lower())

    meaningful_words = [
        word for word in words
        if word not in SEARCH_STOP_WORDS
    ]

    return " ".join(meaningful_words)


def is_faq_request(message):
    """Identify general support questions that should bypass product search."""

    faq_keywords = {
        "return", "refund", "exchange", "delivery", "shipping",
        "warranty", "payment", "invoice", "cancel", "cancellation",
        "order status", "track order", "tracking", "replacement",
        "damaged", "defective"
    }

    text = message.lower()

    return any(keyword in text for keyword in faq_keywords)


def is_escalation_request(message):
    """Identify clear requests for human support or issue escalation."""
    text = message.lower()

    escalation_phrases = (
        "human support",
        "human representative",
        "support representative",
        "speak to a human",
        "talk to a human",
        "speak to an agent",
        "talk to an agent",
        "human agent",
        "live agent",
        "speak to a person",
        "talk to a person",
        "real person",
        "escalate",
        "escalation",
        "support team",
    )

    return any(phrase in text for phrase in escalation_phrases)


def is_catalogue_request(message):
    text = message.lower()

    phrases = [
        "all products",
        "all available products",
        "available products",
        "product catalogue",
        "product catalog",
        "all items",
        "available items",
        "list products",
        "show products",
        "show me all",
        "list all",
        "display all",
        "entire catalogue",
        "entire catalog",
        "all the products",
    ]

    return any(phrase in text for phrase in phrases)


def format_product_catalogue(products):
    """Create a readable product list from verified search results."""

    lines = [
        "NOVATECH AVAILABLE PRODUCT CATALOGUE",
        "------------------------------------",
        f"Total products found: {len(products)}",
        "",
    ]

    for index, product in enumerate(products, start=1):
        lines.extend([
            f"{index}. {product['product_name']}",
            f"   Product ID: {product['product_id']}",
            f"   Category: {product['category']}",
            f"   Price: ₹{product['price_inr']:,.2f}",
            f"   Available stock: {product['available_stock']}",
            "",
        ])

    lines.append("All information is retrieved from the NovaTech product catalogue.")

    return "\n".join(lines)


def is_confirmation(message):
    text = message.strip().lower()

    exact_confirmations = {
        "yes",
        "yes please",
        "sure",
        "okay",
        "ok",
        "confirm",
        "confirmed",
        "proceed",
        "go ahead",
    }

    if text in exact_confirmations:
        return True

    return bool(
        re.match(r"^(yes|yeah|yep)\b", text)
        and re.search(r"\b(add|proceed|confirm|go ahead)\b", text)
    )


def is_cancellation(message):
    text = message.strip().lower()

    return text in {
        "no",
        "no thanks",
        "cancel",
        "cancel it",
        "don't add",
        "do not add",
        "not now",
        "stop",
    }


def extract_quantity(message):
    text = message.lower()

    word_numbers = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
    }

    match = re.search(
        r"\b(\d+|one|two|three|four|five)\b",
        text,
    )

    if not match:
        return None

    value = match.group(1)

    if value.isdigit():
        return int(value)

    return word_numbers.get(value)


def make_response(customer_id, message):
    return CustomerResponse(
        customer_id=customer_id,
        response=message,
    )


@app.get("/")
def home():
    return {
        "message": "Welcome to NovaTech Ecommerce Support API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/chat", response_model=CustomerResponse)
def chat_with_support(request: CustomerRequest):

    customer_id = request.customer_id.strip()
    message = request.message.strip()

    try:
        pending = load_pending()
        customer_pending = pending.get(customer_id)

        # HANDLE CUSTOMER CONFIRMATION

        if customer_pending and is_confirmation(message):

            quantity = extract_quantity(message)

            if quantity is None:
                quantity = customer_pending["quantity"]

            result = add_to_cart(
                customer_id=customer_id,
                product_id=customer_pending["product_id"],
                quantity=quantity,
                customer_confirmed=True,
            )

            if not result.get("success"):
                pending.pop(customer_id, None)
                save_pending(pending)

                return make_response(
                    customer_id,
                    result.get("message", "Cart addition failed."),
                )

            # VERIFY THE SAVED CART

            cart = get_cart_summary(customer_id)

            if not cart.get("success"):
                raise RuntimeError(
                    "Unable to verify the saved cart."
                )

            matching_items = [
                item for item in cart.get("items", [])
                if item["product_id"] == customer_pending["product_id"]
            ]

            if not matching_items:
                raise RuntimeError(
                    "Cart update could not be verified."
                )

            pending.pop(customer_id, None)
            save_pending(pending)

            item = matching_items[0]

            return make_response(
                customer_id,
                (
                    "Cart addition successful!\n\n"
                    f"Product: {item['product_name']}\n"
                    f"Quantity in cart: {item['quantity']}\n"
                    f"Unit price: ₹{item['unit_price_inr']:.2f}\n"
                    f"Line total: ₹{item['line_total_inr']:.2f}\n\n"
                    "The cart workbook has been updated and verified."
                ),
            )

        # HANDLE CUSTOMER CANCELLATION

        if customer_pending and is_cancellation(message):

            pending.pop(customer_id, None)
            save_pending(pending)

            return make_response(
                customer_id,
                "No product was added. Your pending cart request was cancelled.",
            )

        # ROUTE HUMAN SUPPORT AND ESCALATION REQUESTS TO CREWAI

        if is_escalation_request(message):
            result = process_customer_request(
                customer_message=message,
                customer_id=customer_id,
            )
            return make_response(customer_id, str(result))

        # HANDLE COMPLETE PRODUCT CATALOGUE REQUESTS

        if is_catalogue_request(message) and not is_faq_request(message):

            product_results = search_products(message)

            if product_results.get("success"):
                products = product_results.get("products", [])

                return make_response(
                    customer_id,
                    format_product_catalogue(products),
                )

        # SEARCH SPECIFIC PRODUCTS

        search_query = normalize_search_query(message)

        if search_query and not is_faq_request(message):
            product_results = search_products(search_query)

            if product_results.get("success"):
                products = product_results.get("products", [])

                # Prefer matches against the actual product name
                exact_matches = [
                    product for product in products
                    if all(
                        term in product["product_name"].lower()
                        for term in search_query.split()
                    )
                ]

                if exact_matches:
                    products = exact_matches


                # Return multiple product matches as a readable list
                if len(products) > 1:
                    return make_response(
                        customer_id,
                        format_product_catalogue(products),
                    )

                # Preserve confirmation before adding one product
                if len(products) == 1:

                    product = products[0]
                    quantity = extract_quantity(message) or 1

                    pending[customer_id] = {
                        "product_id": product["product_id"],
                        "product_name": product["product_name"],
                        "quantity": quantity,
                        "unit_price_inr": product["price_inr"],
                    }

                    save_pending(pending)

                    return make_response(
                        customer_id,
                        (
                            f"Product found: {product['product_name']}\n"
                            f"Product ID: {product['product_id']}\n"
                            f"Price: ₹{product['price_inr']:.2f}\n"
                            f"Available stock: {product['available_stock']}\n"
                            f"Requested quantity: {quantity}\n\n"
                            "Would you like me to add this product to your cart? "
                            "Please reply YES to confirm or NO to cancel."
                        ),
                    )

        # GENERAL CUSTOMER SUPPORT THROUGH CREWAI

        result = process_customer_request(
            customer_message=message,
            customer_id=customer_id,
        )

        return make_response(customer_id, str(result))

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to process the request: {str(error)}",
        ) from error
