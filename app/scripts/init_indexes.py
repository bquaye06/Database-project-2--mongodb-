from app.db.mongo import get_db
from pymongo import ASCENDING, DESCENDING

def run():
    db = get_db()
    col = db.products
    
    # Single-field indexes
    col.create_index([("name", ASCENDING)], name="idx_products_name")
    col.create_index([("price", ASCENDING)], name="idx_products_price")
    col.create_index([("quantity", ASCENDING)], name="idx_products_quantity")
    col.create_index([("created_at", DESCENDING)], name="idx_products_created_at_desc")
    col.create_index([("updated_at", DESCENDING)], name="idx_products_updated_at_desc")
    
    # Optional text index for name search
    col.create_index([("name", "text")], name="idx_products_name_text")

    print("Indexes created successfully.")
    for ix in col.list_indexes():
        print(ix)
    
if __name__ == "__main__":
    run()