# 🛒 Shopping AI Assistant

An intelligent, conversational shopping assistant built with **LangChain**, **Streamlit**, and **SQLite**. Users can browse products using natural language or product images, filter by price and rating, manage shopping preferences, inspect past orders, and place orders safely with human-in-the-loop confirmation and input guardrails.

---

## ✨ Features

* **Natural Language Product Search:** Search store inventory with filters for price, organic status, and minimum customer rating.
* **Multimodal Visual Search:** Upload a product image to extract its attributes (category, organic label, search keywords) via a vision LLM and find matching items in the store.
* **Safe Order Confirmation Flow:** Never places an order automatically—lists matching items with IDs and waits for explicit user confirmation (`"yes"`, `"order #2"`, etc.) before calling checkout.
* **Order History & Personalization:** Retrieve past orders by user ID and store custom shopping preferences.
* **Input Guardrail Middleware:** Intercepts out of scope questions before it reaches to the agent.
* **Interactive Web UI:** Built with **Streamlit** for seamless chat and image upload interactions.

---

## 🏗️ Architecture & Agent Tools

The agent is powered by LangChain's `create_agent` with custom tools backed by a local SQLite database (`store.db`):

| Tool | Description |
| :--- | :--- |
| `search_products` | Queries `store.db` for matching items with optional price and organic filters. |
| `get_rating` | Fetches the average customer rating for each candidate product. |
| `checkout` | Validates product availability and records confirmed orders in the `orders` table. |
| `describe_product_image` | Uses a vision model to analyze uploaded product images and return structured JSON attributes. |
| `get_past_orders` | Retrieves order history for a given `user_id`. |
| `add_user_preferences` | Saves user dietary or shopping preferences to the database. |

---

## 📁 Project Structure

```text
shopping_ai_assistant/
├── src/
│   └── shopping_ai_assistant/
│       ├── app.py               # Streamlit web interface
│       ├── shopping_agent.py    # LangChain agent, tools, system prompt & guardrail middleware
│       ├── schema.sql           # SQLite database schema
│       └── store.db             # SQLite database instance
├── pyproject.toml               # Project dependencies (managed with uv)
└── README.md
```

---

## 🚀 Getting Started

### 1. Prerequisites
* Python 3.12+
* [`uv`](https://docs.astral.sh/uv/) package manager
* An API key for your configured LLM provider (e.g., OpenAI or Google Gemini)

### 2. Installation

Clone the repository and install dependencies using `uv`:

```bash
git clone <your-repo-url>
cd shopping_ai_assistant
uv sync
```

### 3. Environment Setup

Create a `.env` file in the root directory and add your API key:

```env
OPENAI_API_KEY=your_api_key_here
# or
GOOGLE_API_KEY=your_api_key_here
#or
OPEN_ROUTER_API_KEY=you_api_key_here
```
In this project I'm using open router api key if you want to use something else you will need to change model name and base url in the shopping agent file.

### 4. Initialize the Database (if needed)

If `store.db` is not yet created, initialize it using `schema.sql`:

```bash
sqlite3 src/shopping_ai_assistant/store.db < src/shopping_ai_assistant/schema.sql
```

### 5. Run the Application

Start the Streamlit app:

```bash
uv run streamlit run src/shopping_ai_assistant/app.py
```

---

## 💬 Example Prompts

* **Browsing:** *"I want to buy organic honey with a 4.5+ rating for less than \$20."*
* **Ordering:** *"Yes, order number 1."*
* **Visual Search:** *(Upload a photo of olive oil)* *"Find products similar to this image."*
* **Preferences:** *"Save my preference: I prefer organic and gluten-free items. My user ID is 1."*
* **Order History:** *"Show my past orders for user ID 1."*

---

## 🛡️ Guardrails & Safety

* **Pre-Agent Input Guardrail:** Uses `@before_agent(can_jump_to=["end"])` middleware to block prompt-injection attempts and overly long inputs while safely allowing multimodal image uploads.
* **Strict Checkout Policy:** Enforced at the system prompt level so `checkout` is never triggered without explicit user confirmation and a verified `(ID:X)` from the conversation history.