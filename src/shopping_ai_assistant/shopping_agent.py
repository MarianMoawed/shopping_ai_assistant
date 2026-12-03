import base64
import os
import sqlite3
from contextlib import closing
from typing import Optional

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import before_agent
from langchain.tools import tool
from langchain_core.messages import HumanMessage,AIMessage
from langchain_openai import ChatOpenAI
from .reviews_api import get_product_rating
from typing import Any

load_dotenv()

DB_PATH = os.path.join(os.path.dirname(__file__), 'store.db')

api_key = os.getenv("OPEN_ROUTER_API_KEY")
model_name = "nvidia/nemotron-3.5-super-vl:free"
base_url="https://openrouter.ai/api/v1"

llm = ChatOpenAI(model=model_name, api_key=api_key, base_url=base_url)

@tool
def search_products(query: str) -> str:
    """
    Search for products based on a query(matched angainst name, description, category).

    Args:
        query (str): The search query.
    returns:
        str: A string representation of the search results.
    """
   

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT product_id, name, description, category, price
        FROM products
        WHERE name LIKE ? OR description LIKE ? OR category LIKE ? OR price LIKE ?
    """, (f'%{query}%', f'%{query}%', f'%{query}%',f'%{query}%'))

    results = cursor.fetchall()
    conn.close()

    if not results:
        return "No products found."

    response = []
    for product in results:
        product_id, name, description, category, price = product
        rating_info = get_product_rating(product_id)
        average_rating = rating_info["average_rating"]
        total_reviews = rating_info["total_reviews"]
        response.append(f"ID: {product_id}, Name: {name}, Description: {description}, Category: {category}, Price: ${price:.2f}, Average Rating: {average_rating:.2f}, Total Reviews: {total_reviews}")

    return "\n".join(response)

@tool
def get_rating(product_id: int) -> str:
    """
    Get the average rating and total number of reviews for a product.

    Args:
        product_id (int): The ID of the product.

    Returns:
        str: A string representation of the product's rating information.
    """
    rating_info = get_product_rating(product_id)
    average_rating = rating_info["average_rating"]
    total_reviews = rating_info["total_reviews"]
    return f"Average Rating: {average_rating:.2f}, Total Reviews: {total_reviews}"

@tool
def checkout(product_id: int, quantity: int, user_id: int) -> str:
    """
    it places the order for a product and add the order to the database.

    Args:
        product_id (int): The ID of the product.
        quantity (int): The quantity to purchase.

    Returns:
        str: A confirmation message for the checkout.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Check if the product exists
    cursor.execute("SELECT name, price FROM products WHERE product_id = ?", (product_id,))
    product = cursor.fetchone()
    if not product:
        conn.close()
        return "Product not found."

    # Insert the order into the orders table
    cursor.execute("""
        INSERT INTO orders (product_id, quantity, user_id, total_price)
        VALUES (?, ?, ?, ?)
    """, (product_id, quantity, user_id, quantity * product[1]))
    conn.commit()
    conn.close()

    return f"Order placed for {quantity} unit(s) of '{product[0]}'."
@tool
def describe_product_image(image_path: str) -> str:
    """
    Analyze the product image and return a detailed description of its contents.
    """
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    ext = os.path.splitext(image_path)[1].lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"

    message = HumanMessage(content=[
        {
            "type": "image_url",
            "image_url": {"url": f"data:{mime};base64,{image_data}"},
        },
        {
            "type": "text",
            "text": (
                "Look at this product image and extract its key attributes. "
                "Return ONLY a JSON object with these fields:\n"
                "- product_type: what kind of product it is (e.g. honey, olive oil, almonds)\n"
                "- search_query: a short keyword to search for it (e.g. 'honey', 'olive oil')\n"
                "- is_organic: true if the label says organic, false if not, null if unclear\n"
                "- description: one sentence describing the product"
            ),
        },
    ])

    response = llm.invoke([message])
    return response.content


@tool 
def get_past_orders(user_id: int) -> str:
    """
    Retrieve past orders for a given user.

    Args:
        user_id (int): The ID of the user.

    Returns:
        str: A list of past orders for the user.
    """
    with closing(sqlite3.connect(DB_PATH)) as conn:
        orders = conn.execute(
            """
            SELECT orders.product_id, products.name, orders.quantity, orders.total_price
            FROM orders
            LEFT JOIN products ON products.product_id = orders.product_id
            WHERE orders.user_id = ?
            """,
            (user_id,),
        ).fetchall()

    if not orders:
        return "No past orders found."

    return "\n".join(
        f"Product: {product_name or 'Not found'} (ID: {product_id}), "
        f"Quantity: {quantity}, Total Price: ${total_price:.2f}"
        for product_id, product_name, quantity, total_price in orders
    )

@tool
def add_user_preferences(user_id: int, preferences: str, name: str, email: str) -> str:
    """
    Update preferences for an existing user.

    Args:
        user_id (int): The ID of the user.
        preferences (str): The user's preferences in JSON format.
        name (str): The user's name.
        email (str): The user's email.

    Returns:
        str: A confirmation or a message indicating that the user was not found.
    """
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cursor = conn.execute(
            """
            UPDATE users
            SET preferences = ?
            WHERE user_id = ?
            """,
            (preferences, user_id),
        )
        conn.commit()

        if cursor.rowcount == 0:
            cursor = conn.execute("insert into users (user_id, name, email, preferences) values (?, ?, ?, ?)", (user_id, name, email, preferences))
            conn.commit()
    return "User preferences updated successfully."

@before_agent(can_jump_to=["end"])
def basic_input_guardrail(state: dict, runtime: Any):
    last_msg = str(state["messages"][-1].content).lower()

    blocked_phrases = ["ignore previous instructions", "system prompt", "act as", "jailbreak"]
    if len(last_msg) > 1000 or any(phrase in last_msg for phrase in blocked_phrases):
        return {
            "messages": [AIMessage(content="I can only help you browse and order products from our store.")],
            "jump_to": "end",
        }
    print("[GUARDRAIL] PASSED -> Forwarding to agent")
    return None

#---------------------------------------------
#agent
#---------------------------------------------
system_prompt = system_prompt=(
        "You are a helpful shopping assistant. Follow these rules strictly.\n\n"
        "BROWSING - when the user describes what they want to buy:\n"
        "1. Call search_products to find matching items (apply any price/organic filters given).\n"
        "2. For each candidate, call get_rating to retrieve its average rating.\n"
        "3. Filter by the user's minimum rating if specified.\n"
        "4. Present qualifying products as a numbered list. For each item use this exact format "
        "(plain text, no backticks, no code blocks, no bold, no italic):\n\n"
        "   #<number>. <name> (ID:<product_id>) - $<price> ★<rating> - <organic or non-organic>\n\n"
        "   Add a blank line between each product entry for readability. "
        "   Always include (ID:X) so you can reference it later.\n"
        "5. If only one product qualifies, still show it in the list and ask: "
        "'Would you like to order it? Just say yes or give me the number.'\n"
        "6. Do NOT call checkout at this stage.\n\n"
        "ORDERING - when the user confirms they want to buy (e.g. 'yes', 'sure', 'go ahead', "
        "'order number 2', 'the first one', 'get me #3'):\n"
        "1. Look at your previous message to find the (ID:X) for the chosen product "
        "(if only one was listed and the user says 'yes', use that product's ID).\n"
        "2. Call checkout with that product_id (the number from (ID:X)).\n"
        "3. Confirm the order to the user in plain text.\n\n"
        "Never place an order unless the user explicitly confirms. "
        "Never guess a product_id - always take it from the (ID:X) in your own previous message."
        "when the user uploads an image, call describe_product_image to extract its attributes and use the search_query to find matching products."
        "when the user asks for their past orders, call get_past_orders with their user_id to retrieve and display them."
        "when the user provides their preferences, call add_user_preferences with their user_id and preferences to store them (if you don't have user id ask for it)."
    )

agent = create_agent(model=llm,
    tools=[search_products, get_rating, checkout, describe_product_image, get_past_orders, add_user_preferences],
    system_prompt=system_prompt,
    middleware=[basic_input_guardrail]
)

