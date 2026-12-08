# NovaTech — CrewAI Ecommerce Customer Support Agent

## 1. Project Overview

NovaTech is an AI-powered ecommerce customer support application built using CrewAI, FastAPI, Streamlit and Python.

The application uses a multi-agent architecture to help customers discover products, check product details, manage shopping carts, retrieve FAQ information and escalate unresolved issues to human support through Gmail SMTP.

The project demonstrates how multiple specialised AI agents can collaborate to handle ecommerce customer support workflows.

## 2. Key Features

- **Product Discovery:** Search the product catalogue by product name, category or description.
- **Product Details:** Retrieve product descriptions, prices and available stock.
- **Shopping Cart:** Add products after explicit customer confirmation.
- **Stock Validation:** Validate requested quantities against available inventory.
- **Quantity Consolidation:** Combine repeated additions of the same product.
- **Cart Summary:** Display cart quantities and calculated totals.
- **FAQ Support:** Retrieve answers from the approved project FAQ file.
- **Human Escalation:** Send unresolved customer issues to the configured support email using Gmail SMTP.
- **API Integration:** Process customer requests through FastAPI.
- **Web Interface:** Interact with the application through Streamlit.

## 3. Multi-Agent Architecture

NovaTech uses four specialised CrewAI agents.

### 1. Manager / Orchestrator Agent
- Understands customer requests.
- Coordinates the specialist agents.
- Delegates work to the appropriate agent.
- Prepares the final customer response.

### 2. Order Agent
- Searches the product catalogue.
- Retrieves product information.
- Checks available stock.
- Manages confirmed cart additions.
- Retrieves cart summaries.

### 3. Customer Support Agent
- Handles customer questions.
- Searches the approved FAQ.
- Provides information about supported ecommerce topics.
- Avoids inventing unsupported policies.

### 4. Escalation Agent
- Handles unresolved customer issues requiring human assistance.
- Prepares an escalation summary.
- Uses the Gmail SMTP tool to notify the configured support recipient.
- Reports email success or failure based on the tool result.

## 4. Application Architecture

```mermaid
flowchart TD
    A[Customer] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]
    C --> D[CrewAI Manager]
    D --> E[Order Agent]
    D --> F[Customer Support Agent]
    D --> G[Escalation Agent]
    E --> H[Excel Product Catalogue and Cart]
    F --> I[FAQ Knowledge File]
    G --> J[Gmail SMTP]
    H --> K[Customer Response]
    I --> K
    J --> K
    K --> B
```

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| CrewAI | Multi-agent orchestration |
| OpenAI | Language model |
| FastAPI | Backend API |
| Streamlit | Frontend interface |
| OpenPyXL | Excel data operations |
| Gmail SMTP | Email escalation |
| Pydantic | Data validation |
| Pytest | Automated testing |
| Git and GitHub | Version control |

## 6. Project Structure

```text
CrewAI_Ecommerce_Support_Agent/
│
├── app.py
├── api.py
├── agents.py
├── tasks.py
├── crew.py
├── tools.py
├── email_service.py
│
├── data/
│   ├── create_data.py
│   ├── products.xlsx
│   ├── cart.xlsx
│   └── faq.txt
│
├── tests/
│   └── test_tools.py
│
├── screenshots/
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## 7. Installation and Setup

### Prerequisites

- Python 3.13
- VS Code or another Python IDE
- OpenAI API key
- Gmail account with 2-Step Verification enabled
- Gmail App Password

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CrewAI_Ecommerce_Support_Agent
```

### Step 2: Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Configure:

```env
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=openai/gpt-4o-mini

GMAIL_USER=your_gmail_address
GMAIL_APP_PASSWORD=your_gmail_app_password
SUPPORT_ESCALATION_EMAIL=your_support_email
```

Never commit your actual `.env` file or credentials to GitHub.

### Step 5: Initialise application data

If you need to recreate the sample data, run:

```bash
python data/create_data.py
```

Note: Reinitialising data may replace existing sample workbook contents.

## 8. Running the Application

### Start FastAPI

Open the first terminal:

```bash
source .venv/bin/activate
uvicorn api:app --reload
```

API address:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

### Start Streamlit

Open a second terminal:

```bash
source .venv/bin/activate
streamlit run app.py
```

Open the local Streamlit URL displayed in the terminal, normally:

```text
http://localhost:8501
```

Keep both servers running while using the application.

## 9. Gmail SMTP Escalation

NovaTech uses Python's built-in SMTP functionality to send escalation notifications.

The email service:
- Connects to Gmail using SMTP over SSL.
- Authenticates using the Gmail App Password.
- Sends an escalation notification to the configured support recipient.
- Returns a success or failure result.

The Escalation Agent must not claim that an email was sent unless the email service confirms success.

## 10. Testing

Run the automated tests:

```bash
python -m pytest -v
```

### Verified Test Results

| Test Case | Result |
|---|---|
| Product search | PASSED |
| Product details | PASSED |
| Customer confirmation required | PASSED |
| Stock validation | PASSED |
| Repeated product additions | PASSED |
| Cart total calculation | PASSED |
| FAQ retrieval | PASSED |

**Latest verified result: 7 passed in 0.73 seconds.**

Note: The current test fixture resets the cart workbook during testing. Back up important cart data before running the tests.

## 11. Security Practices

- Store API keys and Gmail App Passwords in `.env`.
- Keep `.env` excluded from Git.
- Use `.env.example` with placeholders only.
- Never expose credentials in screenshots or GitHub.
- Keep the virtual environment outside version control.

## 12. Project Outcome

NovaTech demonstrates a practical multi-agent ecommerce customer support workflow.

It brings together product discovery, shopping cart operations, FAQ-based support, backend API integration and human escalation through email.

The project illustrates how specialised AI agents can collaborate to support real-world business workflows.

---

**Project:** NovaTech — CrewAI Ecommerce Customer Support Agent
**Framework:** CrewAI
**Backend:** FastAPI
**Frontend:** Streamlit
**Email Integration:** Gmail SMTP
**Testing:** Pytest
