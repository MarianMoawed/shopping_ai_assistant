"""
Reviews API - reads from the `reviews` table in store.db and returns
aggregated rating information for products.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'store.db')

def get_product_rating(product_id: int) -> dict:
    """
    Get the average rating and total number of reviews for a product.

    Args:
        product_id (int): The ID of the product.

    Returns:
        dict: A dictionary containing the average rating and total number of reviews.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT AVG(rating) as average_rating, COUNT(*) as total_reviews
        FROM reviews
        WHERE product_id = ?
    """, (product_id,))

    result = cursor.fetchone()
    conn.close()

    return {
        "average_rating": result[0] if result[0] is not None else 0,
        "total_reviews": result[1] if result[1] is not None else 0
    }


def get_ratings_for_products(product_ids: list) -> dict:
    """
    Get the average ratings and total number of reviews for multiple products.

    Args:
        product_ids (list): A list of product IDs.

    Returns:
        dict: A dictionary with product IDs as keys and their rating information as values.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Create a placeholder for each product ID
    placeholders = ','.join('?' * len(product_ids))
    
    cursor.execute(f"""
        SELECT product_id, AVG(rating) as average_rating, COUNT(*) as total_reviews
        FROM reviews
        WHERE product_id IN ({placeholders})
        GROUP BY product_id
    """, product_ids)

    results = cursor.fetchall()
    conn.close()

    return {
        row[0]: {
            "average_rating": row[1] if row[1] is not None else 0,
            "total_reviews": row[2] if row[2] is not None else 0
        }
        for row in results
    }


if __name__ == "__main__":
    # Example usage
    # product_id = 1
    # rating_info = get_product_rating(product_id)
    # print(f"Product ID {product_id} - Average Rating: {rating_info['average_rating']}, Total Reviews: {rating_info['total_reviews']}")

    product_ids = [1, 2, 3]
    ratings_info = get_ratings_for_products(product_ids)
    for pid, info in ratings_info.items():
        print(f"Product ID {pid} - Average Rating: {info['average_rating']}, Total Reviews: {info['total_reviews']}")