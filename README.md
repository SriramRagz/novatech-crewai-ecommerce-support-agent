# NovaTech - CrewAI Ecommerce Customer Support Agent

A multi-agent customer support application for a sample online store. A manager agent coordinates three specialists that search products, manage a cart, answer FAQs from an approved file and escalate unresolved issues to a human by email.

## At a glance

| | |
|---|---|
| **Problem** | Support teams spend time on repeat questions (product details, stock, cart help, policies) before real problems reach a person. |
| **Approach** | A hierarchical CrewAI crew: a manager delegates to an order specialist, a support specialist and an escalation specialist, each with its own tools. |
| **Stack** | Python, CrewAI, OpenAI `gpt-4o-mini`, FastAPI, Streamlit, OpenPyXL, Gmail SMTP, Pydantic, Pytest |
| **Data** | Sample product catalogue and cart in Excel workbooks, plus an approved `faq.txt` |
| **Status** | Working demo with automated tests for the tool layer |

## How it works

```mermaid
flowchart TD
    C[Customer] --> UI[Streamlit app]
    UI --> API[FastAPI backend]
    API --> M[Manager agent<br/>hierarchical process]
    M --> O[Order agent]
    M --> S[Customer support agent]
    M --> E[Escalation agent]
    O --> X[(products.xlsx / cart.xlsx)]
    S --> F[(faq.txt)]
    E --> G[Gmail SMTP]
    X --> R[Response to customer]
    F --> R
    G --> R
    R --> UI
```

### The agents

| Agent | Responsibility | Tools |
|---|---|---|
| Manager | Understands the request, delegates and writes the final reply | Delegation |
| Order specialist | Product search and details, stock checks, cart additions and summaries | `search_products`, `get_product_details`, `add_to_cart`, `get_cart_summary` |
| Support specialist | Answers questions from the approved FAQ without inventing policies | `search_faq` |
| Escalation specialist | Summarises an unresolved issue and notifies a human | `send_escalation_email` |

## Guardrails built into the design

- **Explicit confirmation before changing a cart.** `add_to_cart` refuses to run unless `customer_confirmed` is true, and a test checks this.
- **Stock validation.** Requested quantities are checked against available inventory, and repeated additions of one product are merged.
- **FAQ-only policy answers.** The support agent answers from `data/faq.txt` and is told not to invent policies.
- **Honest escalation status.** The escalation agent must not claim an email was sent unless the email service returns success.
- **Secrets stay local.** API keys and the Gmail App Password live in `.env`, which is excluded from Git. Only `.env.example` is committed.

## Quick start

Prerequisites: Python 3.13, an OpenAI API key, and (for escalation) a Gmail account with 2-Step Verification and an App Password.

```bash
git clone https://github.com/SriramRagz/novatech-crewai-ecommerce-support-agent.git
cd novatech-crewai-ecommerce-support-agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env`:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=openai/gpt-4o-mini
GMAIL_USER=your_gmail_address
GMAIL_APP_PASSWORD=your_gmail_app_password
SUPPORT_ESCALATION_EMAIL=your_support_email
```

Optional: recreate the sample data (this replaces the sample workbooks).

```bash
python data/create_data.py
```

Run the backend (terminal 1) and the interface (terminal 2, same virtual environment):

```bash
uvicorn api:app --reload
streamlit run app.py
```

API docs: http://127.0.0.1:8000/docs | App: http://localhost:8501

## Testing

```bash
python -m pytest -v
```

Seven tests cover the tool layer: product search, product details, confirmation required, stock validation, repeated additions, cart totals and FAQ retrieval. Latest recorded result: 7 passed.

The tests reset the sample cart workbook, so back up `data/cart.xlsx` first if it holds anything you want to keep.

## Repository contents

```text
.
├── app.py              # Streamlit interface
├── api.py              # FastAPI endpoints
├── agents.py           # the four agents and their tools
├── tasks.py            # task definitions
├── crew.py             # hierarchical crew assembly
├── tools.py            # catalogue, cart and FAQ tools
├── email_service.py    # Gmail SMTP escalation
├── data/               # sample workbooks, FAQ, data generator
├── tests/test_tools.py
└── requirements.txt
```

## Design notes and known limits

- **Tests cover tools, not agent behaviour.** Routing decisions made by the language model are not covered by automated tests. A set of scripted customer conversations with expected outcomes would close that gap.
- **Excel is a demo data store.** It is not designed for concurrent users or production traffic. A database is the next step for real use.
- **Sample data only.** Products, stock and FAQ content are fictional.
- **Escalation depends on the Gmail App Password configuration.** If sending fails, the agent reports the failure.

## Roadmap

1. Add scripted end-to-end conversations and report pass rates, token cost and latency per conversation.
2. Move products and carts to a database and add customer authentication.
3. Add order status and returns tools.
4. Compare this CrewAI build with the AutoGen version in [ecommerce-support-agent-autogen](https://github.com/SriramRagz/ecommerce-support-agent-autogen) on the same test conversations.
