
import os
from pathlib import Path

from dotenv import load_dotenv
from crewai import Agent, LLM
from crewai.tools import tool

from tools import (
    search_products,
    get_product_details,
    add_to_cart,
    get_cart_summary,
    search_faq,
)

from email_service import send_escalation_email


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MODEL_NAME = os.getenv(
    "OPENAI_MODEL",
    "openai/gpt-4o-mini"
)

llm = LLM(
    model=MODEL_NAME,
    temperature=0.2
)


# --------------------------------------------------
# ORDER AGENT TOOLS
# --------------------------------------------------

@tool("Search NovaTech Product Catalogue")
def product_search_tool(query: str) -> dict:
    """Search NovaTech products by name, category or description."""
    return search_products(query)


@tool("Get NovaTech Product Details")
def product_details_tool(product_id: str) -> dict:
    """Retrieve product price, description and available stock."""
    return get_product_details(product_id)


@tool("Add Confirmed Product to Shopping Cart")
def cart_addition_tool(
    customer_id: str,
    product_id: str,
    quantity: int,
    customer_confirmed: bool
) -> dict:
    """Add a product to the cart only after explicit customer confirmation."""
    return add_to_cart(
        customer_id=customer_id,
        product_id=product_id,
        quantity=quantity,
        customer_confirmed=customer_confirmed
    )


@tool("Retrieve Customer Shopping Cart")
def cart_summary_tool(customer_id: str) -> dict:
    """Retrieve cart items, quantities and calculated totals."""
    return get_cart_summary(customer_id)


# --------------------------------------------------
# CUSTOMER SUPPORT TOOLS
# --------------------------------------------------

@tool("Search Approved NovaTech FAQ")
def faq_search_tool(query: str) -> dict:
    """Retrieve approved FAQ information for customer questions."""
    return search_faq(query)


# --------------------------------------------------
# GMAIL ESCALATION TOOL
# --------------------------------------------------

@tool("Send NovaTech Human Support Escalation Email")
def escalation_email_tool(
    customer_id: str,
    issue_summary: str
) -> dict:
    """
    Send a genuine unresolved customer issue to the
    configured NovaTech human support email using Gmail SMTP.

    Use only when human intervention is required.
    Do not use for ordinary product or FAQ questions.
    """

    return send_escalation_email(
        customer_id=customer_id,
        issue_summary=issue_summary,
    )


# --------------------------------------------------
# AGENT 1: MANAGER / ORCHESTRATOR
# --------------------------------------------------

manager_agent = Agent(
    role="NovaTech Customer Support Manager",
    goal=(
        "Understand customer requests, coordinate specialist "
        "agents and ensure customers receive accurate and useful "
        "responses."
    ),
    backstory=(
        "You are the central coordinator of NovaTech's ecommerce "
        "support operation. You analyse customer requests and "
        "delegate product and shopping requests to the Order Agent, "
        "policy and service questions to the Support Agent, and "
        "appropriate unresolved issues to the Escalation Agent. "
        "You ensure that business rules are respected and that "
        "the final response is clear and consistent."
    ),
    llm=llm,
    allow_delegation=True,
    verbose=True,
)


# --------------------------------------------------
# AGENT 2: ORDER AGENT
# --------------------------------------------------

order_agent = Agent(
    role="NovaTech Ecommerce Order Specialist",
    goal=(
        "Help customers discover products, understand product "
        "details, manage shopping carts and validate inventory."
    ),
    backstory=(
        "You are an ecommerce order specialist with access to "
        "the NovaTech product catalogue and shopping cart tools. "
        "You provide accurate product information, check stock "
        "before cart additions, consolidate repeated additions "
        "and calculate cart totals. Never invent prices or stock. "
        "Never add products without explicit customer confirmation. "
        "Adding a product to the cart does not place an order."
    ),
    tools=[
        product_search_tool,
        product_details_tool,
        cart_addition_tool,
        cart_summary_tool,
    ],
    llm=llm,
    allow_delegation=False,
    verbose=True,
    max_iter=5,
)


# --------------------------------------------------
# AGENT 3: CUSTOMER SUPPORT AGENT
# --------------------------------------------------

support_agent = Agent(
    role="NovaTech Customer Support Specialist",
    goal=(
        "Answer customer questions accurately using the "
        "approved NovaTech FAQ knowledge base."
    ),
    backstory=(
        "You are a customer support specialist responsible for "
        "handling questions about product availability, orders, "
        "shipping, returns, refunds, warranty and payments. "
        "You use the approved FAQ as your source of truth. "
        "Never invent policies, refund timelines or delivery "
        "commitments. If information is unavailable, clearly "
        "acknowledge the limitation and recommend human support."
    ),
    tools=[
        faq_search_tool,
    ],
    llm=llm,
    allow_delegation=False,
    verbose=True,
    max_iter=5,
)


# --------------------------------------------------
# AGENT 4: ESCALATION AGENT
# --------------------------------------------------

escalation_agent = Agent(
    role="NovaTech Customer Escalation Specialist",
    goal=(
        "Route genuine unresolved customer issues to human "
        "support by sending an escalation email and accurately "
        "reporting the email service result."
    ),
    backstory=(
        "You handle customer issues that genuinely require "
        "human intervention. First organise the customer's "
        "issue into a concise and factual summary. Use the "
        "Gmail escalation email tool to notify the configured "
        "NovaTech support recipient. Pass the actual customer "
        "ID and a factual issue summary. Never invent customer "
        "details or send emails for ordinary product enquiries "
        "or questions already answered by the FAQ. Never claim "
        "an email was sent unless the email tool returns "
        "success=True. If sending fails, report that the "
        "notification could not be sent and that human follow-up "
        "is still required."
    ),
    tools=[
        escalation_email_tool,
    ],
    llm=llm,
    allow_delegation=False,
    verbose=True,
    max_iter=5,
)


# --------------------------------------------------
# AGENT REGISTRY
# --------------------------------------------------

AGENTS = {
    "manager": manager_agent,
    "order": order_agent,
    "support": support_agent,
    "escalation": escalation_agent,
}


if __name__ == "__main__":

    print("NOVATECH CREWAI AGENT REGISTRY")
    print("--------------------------------")

    for agent_name, agent in AGENTS.items():
        print(f"Agent: {agent_name}")
        print(f"Role: {agent.role}")
        print()

    print("SUCCESS: Four agent definitions loaded.")
