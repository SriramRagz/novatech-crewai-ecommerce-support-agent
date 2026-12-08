
from crewai import Task

from agents import manager_agent


def create_customer_support_task(
    customer_message: str,
    customer_id: str
) -> Task:
    """
    Create a customer support task for the NovaTech manager.

    The manager delegates relevant work to specialist agents.
    """

    return Task(
        description=f"""
        Handle the following NovaTech ecommerce customer request.

        CUSTOMER ID:
        {customer_id}

        CUSTOMER MESSAGE:
        {customer_message}

        YOUR RESPONSIBILITIES:

        1. Understand the customer's request.

        2. Delegate product discovery, product details,
           cart operations and stock validation to the Order Agent.

        3. Delegate FAQ, delivery, refund, return and warranty
           questions to the Customer Support Agent.

        4. Delegate unresolved issues requiring human assistance
           to the Escalation Agent.

        5. Coordinate the specialist agents and prepare
           one clear final response.

        BUSINESS RULES:

        - Never invent product prices or stock quantities.
        - Require explicit customer confirmation before
          adding products to the cart.
        - Never exceed available stock.
        - Consolidate repeated product additions.
        - Use only approved FAQ information for policy answers.
        - Never invent refund, warranty or delivery policies.
        - Never claim that an order has been placed.
        - Never claim that an email was sent unless the
          email service confirms successful delivery.
        - If a reduced quantity is needed because of stock
          limitations, explain the available quantity and
          ask the customer for confirmation before proceeding.
        - Preserve the customer's context throughout the task.

        Provide an accurate, professional and customer-friendly
        response based on verified tool results.
        """,
        expected_output="""
        A structured customer support response containing:

        1. Customer request summary.
        2. Relevant product or support information.
        3. Verified cart updates, if applicable.
        4. Product quantities, unit prices and totals, if applicable.
        5. Stock validation results, if applicable.
        6. FAQ-based answers, where relevant.
        7. Escalation status, where applicable.
        8. A clear final response to the customer.

        Do not report an action as completed unless its
        corresponding tool or service confirms success.
        """,
        agent=manager_agent,
    )
