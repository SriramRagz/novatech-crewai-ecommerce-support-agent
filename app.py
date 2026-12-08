
import re
import requests
import streamlit as st

from tools import get_cart_summary


API_URL = "http://127.0.0.1:8000"


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NovaTech | Customer Support",
    page_icon="N",
    layout="wide",
)


# --------------------------------------------------
# PREMIUM BLACK, GOLD AND IVORY THEME
# --------------------------------------------------

st.markdown(
    """
    <style>
    :root {
        --gold: #D4AF37;
        --gold-light: #E8CB70;
        --ivory: #F5F0E6;
        --charcoal: #171717;
        --panel: #202020;
        --muted: #A8A49A;
    }

    .stApp {
        background-color: #111111;
        color: var(--ivory);
    }

    [data-testid="stSidebar"] {
        background-color: #191919;
        border-right: 1px solid #393124;
    }

    [data-testid="stSidebar"] * {
        color: var(--ivory);
    }

    h1, h2, h3 {
        color: var(--ivory) !important;
    }

    .brand-title {
        color: var(--gold);
        font-size: 38px;
        font-weight: 750;
        letter-spacing: 1px;
        margin-bottom: 4px;
    }

    .brand-subtitle {
        color: var(--muted);
        font-size: 15px;
        margin-bottom: 24px;
    }

    .gold-line {
        border: none;
        border-top: 1px solid #574820;
        margin: 20px 0;
    }

    .section-label {
        color: var(--gold);
        font-size: 17px;
        font-weight: 700;
        margin-bottom: 12px;
    }

    .cart-card {
        background: #222222;
        border: 1px solid #514323;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 12px;
    }

    .cart-product {
        color: var(--gold-light);
        font-weight: 700;
        font-size: 15px;
    }

    .cart-detail {
        color: var(--ivory);
        font-size: 13px;
        margin-top: 7px;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
    }

    [data-testid="stMetricValue"] {
        color: var(--gold) !important;
    }

    [data-testid="stChatMessage"] {
        background-color: #202020;
        border: 1px solid #38332A;
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border: 1px solid #806A30;
        border-radius: 12px;
    }

    [data-testid="stChatInput"] textarea {
        color: var(--ivory) !important;
    }

    .stButton > button {
        background-color: var(--gold);
        color: #151515;
        border: none;
        border-radius: 8px;
        font-weight: 700;
    }

    .stButton > button:hover {
        background-color: var(--gold-light);
        color: #111111;
        border: none;
    }

    .footer-text {
        color: #888276;
        font-size: 12px;
        text-align: center;
        margin-top: 25px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------------------------
# CUSTOMER-FACING RESPONSE CLEANER
# --------------------------------------------------

def clean_customer_response(response):
    """
    Clean CrewAI output before displaying it to customers.
    """

    if not isinstance(response, str):
        return str(response)

    marker = "Final Response to the Customer:"

    if marker in response:
        response = response.split(marker, 1)[1]

    response = response.strip()

    # Remove unwanted Markdown markers at the beginning.
    response = re.sub(r"^\*+\s*", "", response)

    return response.strip()


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.markdown(
    '<div class="brand-title">NOVATECH</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="brand-subtitle">'
    'Your premium AI-powered shopping and customer support assistant'
    '</div>',
    unsafe_allow_html=True,
)

st.markdown('<hr class="gold-line">', unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR - CUSTOMER AND CART
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="section-label">CUSTOMER DETAILS</div>',
        unsafe_allow_html=True,
    )

    customer_id = st.text_input(
        "Customer ID",
        value="CUST001",
        key="customer_id",
    ).strip()

    st.markdown('<hr class="gold-line">', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-label">SHOPPING CART</div>',
        unsafe_allow_html=True,
    )

    if customer_id:

        try:
            cart = get_cart_summary(customer_id)

            if cart.get("success"):

                if cart.get("items"):

                    for item in cart["items"]:

                        st.markdown(
                            f"""
                            <div class="cart-card">
                                <div class="cart-product">
                                    {item['product_name']}
                                </div>
                                <div class="cart-detail">
                                    Quantity: {item['quantity']}
                                </div>
                                <div class="cart-detail">
                                    Unit price: ₹{item['unit_price_inr']:,.2f}
                                </div>
                                <div class="cart-detail">
                                    Line total: ₹{item['line_total_inr']:,.2f}
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    st.metric(
                        "TOTAL ITEMS",
                        cart["total_items"],
                    )

                    st.metric(
                        "CART TOTAL",
                        f"₹{cart['grand_total_inr']:,.2f}",
                    )

                else:
                    st.info("Your shopping cart is currently empty.")

            else:
                st.warning("Unable to retrieve cart details.")

        except Exception as error:
            st.error(f"Cart error: {error}")

    st.markdown('<hr class="gold-line">', unsafe_allow_html=True)

    if st.button("Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

    st.markdown(
        """
        <div class="footer-text">
            NOVATECH ECOMMERCE SUPPORT<br>
            AI-POWERED DEMONSTRATION
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.chat_history:

    if message["role"] == "user":

        with st.chat_message("user", avatar="👤"):
            st.markdown(message["content"])

    else:

        with st.chat_message("assistant", avatar="🟡"):
            st.markdown(message["content"])


# --------------------------------------------------
# CUSTOMER CHAT INPUT
# --------------------------------------------------

customer_message = st.chat_input(
    "Ask about products, your cart, refunds or delivery..."
)


if customer_message:

    if not customer_id:

        st.error("Please enter a valid Customer ID.")

    else:

        with st.chat_message("user", avatar="👤"):
            st.markdown(customer_message)

        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": customer_message,
            }
        )

        assistant_response = ""
        refresh_cart = False

        with st.chat_message("assistant", avatar="🟡"):

            with st.spinner("NovaTech assistant is responding..."):

                try:

                    response = requests.post(
                        f"{API_URL}/chat",
                        json={
                            "customer_id": customer_id,
                            "message": customer_message,
                        },
                        timeout=180,
                    )

                    response.raise_for_status()

                    result = response.json()

                    raw_response = result.get(
                        "response",
                        "No response received from the support assistant.",
                    )

                    assistant_response = clean_customer_response(
                        raw_response
                    )

                    st.markdown(assistant_response)

                    if (
                        "cart addition successful" in raw_response.lower()
                        or "added to your cart" in raw_response.lower()
                    ):
                        refresh_cart = True

                except requests.exceptions.ConnectionError:

                    assistant_response = (
                        "Unable to connect to NovaTech. "
                        "Please check whether the FastAPI server is running."
                    )

                    st.error(assistant_response)

                except requests.exceptions.Timeout:

                    assistant_response = (
                        "The request took too long. Please try again."
                    )

                    st.error(assistant_response)

                except requests.exceptions.HTTPError:

                    try:
                        error_details = response.json().get(
                            "detail",
                            response.text,
                        )
                    except ValueError:
                        error_details = response.text

                    assistant_response = (
                        f"API request failed: {error_details}"
                    )

                    st.error(assistant_response)

                except Exception as error:

                    assistant_response = (
                        f"Unexpected application error: {error}"
                    )

                    st.error(assistant_response)

        st.session_state.chat_history.append(
            {
                "role": "assistant",
                "content": assistant_response,
            }
        )

        # Refresh cart automatically after successful addition.
        if refresh_cart:
            st.rerun()
