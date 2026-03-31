from flask_restful import Resource
from app.db.mongo import get_db
from pymongo import UpdateOne
from datetime import datetime, timezone
from bson import ObjectId
from flask import request

def _serialize_product(product: dict) -> dict:
    product["_id"] = str(product["_id"])
    
    # Convert datetime fields to ISO format strings for JSON serialization
    if "created_at" in product and isinstance(product["created_at"], datetime):
        product["created_at"] = product["created_at"].isoformat()
        
    if "updated_at" in product and isinstance(product["updated_at"], datetime):
        product["updated_at"] = product["updated_at"].isoformat()


    return product
    

def _parse_object_id(product_id: str):
    try:
        return ObjectId(product_id)
    except Exception:
        return None

# Resource class for handling product list operations (GET, POST)
class ProductList(Resource):
    # GET /products - List all products
    def get(self):
        db = get_db()
        
    
        # query params
        name = request.args.get("name","").strip()
        min_price = request.args.get("min_price", type=float)
        max_price = request.args.get("max_price", type=float)
        min_quantity = request.args.get("min_quantity", type=int)
        max_quantity = request.args.get("max_quantity", type=int)
        
        sort_by = request.args.get("sort_by", "created_at").strip()
        order = request.args.get("order","desc").lower().strip()
        page = max(request.args.get("page", default=1,type=int) or 1,1)
        limit = request.args.get("limit", default=20, type=int) or 20
        limit = min(max(limit, 1),100)
        
        # filters
        filters = {}
        
        if name:
            filters["name"] = {"$regex": name, "$options": "i"}
        
        if min_price is not None or max_price is not None:
            filters["price"] = {}
            if min_price is not None:
                filters["price"]["$gte"] = min_price
            if max_price is not None:
                filters["price"]["$lte"] = max_price
        
        if min_quantity is not None or max_quantity is not None:
            filters["quantity"] = {}
            if min_quantity is not None:
                filters ["quantity"]["$gte"] = min_quantity
            if max_quantity is not None:
                filters["quantity"]["$lte"] = max_quantity
        
        # sorting
        allowed_sort_fields = {"name", "price", "quantity", "created_at", "updated_at"}
        if sort_by not in allowed_sort_fields:
            sort_by = "created_at"
        sort_dir = 1 if order == "asc" else -1
        
        # Pagination
        skip = (page - 1) * limit
        total = db.products.count_documents(filters)
        
        cursor = (
            db.products.find(filters)
            .sort(sort_by, sort_dir)
            .skip(skip)
            .limit(limit)
        )
        
        items = [_serialize_product(p) for p in cursor]

        applied_filters = {}
        if name:
            applied_filters["name"] = name
        if min_price is not None:
            applied_filters["min_price"] = min_price
        if max_price is not None:
            applied_filters["max_price"] = max_price
        if min_quantity is not None:
            applied_filters["min_quantity"] = min_quantity
        if max_quantity is not None:
            applied_filters["max_quantity"] = max_quantity
        
        # products = list(db.products.find({}).limit(200))
        # return {
        #     "quantity": len(products),
        #     "products": [_serialize_product(p) for p in products]
        #     }, 200
        
        response = {
            "items": items,
            "pagination":{
                "total": total,
                "page": page,
                "limit": limit,
                "pages": (total + limit - 1) // limit   
            },
            "sort":{"by": sort_by, "order": order if order in {"asc", "desc"} else "desc"}
        }

        if applied_filters:
            response["filters"] = applied_filters

        return response, 200
        
        
  
    
    # POST /products - Create a new product
    def post(self):
        db = get_db()
        data = request.get_json(silent=True) or {}
        required_fields = ["name", "price", "quantity"]
        missing_fields = [f for f in required_fields if f not in data]
        if missing_fields:
            return {"error": f"Missing required fields: {', '.join(missing_fields)}"}, 400
        
        now = datetime.now(timezone.utc)
        # Add new_product to the databse
        new_product = {
            "name": data["name"],
            "price": data["price"],
            "quantity": data["quantity"],
            "created_at": now,
            "updated_at": now
        }
        result = db.products.insert_one(new_product)
        return {"message": "Product created", "product_id": str(result.inserted_id)}, 201

# Resource class for handling individual product operations (GET, PUT, DELETE)
class ProductItem(Resource):
    # GET /products/<id> - Get a single product
    def get(self, product_id):
        db = get_db()
        obj_id = _parse_object_id(product_id)
        if not obj_id:
            return {"error": "Invalid product ID"}, 400
        
        product = db.products.find_one({"_id": obj_id})
        if not product:
            return {"error": "Product not found"}, 404
        
        return _serialize_product(product), 200
    
    # PATCH /products/<id> -Update a single product
    def patch(self, product_id):
        db = get_db()
        obj_id = _parse_object_id(product_id)
        if not obj_id:
            return {"error": "Invalid product ID"}, 400
        
        data = request.get_json(silent=True) or {}
        if not data:
            return {"error": "No update data provided"}, 400
        
        allowed = {"name", "price", "quantity"}
        update_data = {k: v for k, v in data.items() if k in allowed}
        if not update_data:
            return {"error": "No valid fields to update"}, 400
        
        update_data["updated_at"] = datetime.now(timezone.utc)
        
        result = db.products.update_one({"_id":obj_id}, {"$set": update_data})
        if result.matched_count == 0:
            return{"error":"Product not found"}, 404
        
        return {"message": "Product updated"},200
        
    # DELETE /products/<id> - Delete a single product
    def delete(self, product_id):
        db = get_db()
        obj_id = _parse_object_id(product_id)
        if not obj_id:
            return {"error": "Invalid product ID"}, 400
        
        result = db.products.delete_one({"_id": obj_id})
        if result.deleted_count == 0:
            return {"error": "Product not found"}, 404
        
        return {"message": "Product deleted"}, 200

# Aggregate endpoint for statistics (e.g., total products, average price)
class ProductStats(Resource):
    def get(self):
        db = get_db()

        pipeline = [
            {
                "$addFields": {
                    "price_num": {
                        "$convert": {"input": "$price", "to": "double", "onError": 0, "onNull": 0}
                    },
                    "quantity_num": {
                        "$convert": {"input": "$quantity", "to": "int", "onError": 0, "onNull": 0}
                    },
                }
            },
            {
                "$group": {
                    "_id": None,
                    "total_products": {"$sum": 1},
                    "avg_price": {"$avg": "$price_num"},
                    "min_price": {"$min": "$price_num"},
                    "max_price": {"$max": "$price_num"},
                    "total_quantity": {"$sum": "$quantity_num"},
                    "inventory_value": {"$sum": {"$multiply": ["$price_num", "$quantity_num"]}},
                }
            },
            {
                "$project": {
                    "_id": 0,
                    "total_products": 1,
                    "avg_price": {"$round": ["$avg_price", 2]},
                    "min_price": {"$round": ["$min_price", 2]},
                    "max_price": {"$round": ["$max_price", 2]},
                    "total_quantity": 1,
                    "inventory_value": {"$round": ["$inventory_value", 2]},
                }
            },
        ]

        result = list(db.products.aggregate(pipeline))
        if not result:
            return {
                "total_products": 0,
                "avg_price": 0,
                "min_price": 0,
                "max_price": 0,
                "total_quantity": 0,
                "inventory_value": 0,
            }, 200

        return result[0], 200

# Resource class for Top Products by Inventory Value
class ProductTop(Resource):
    # GET /products/top - Get top N products by inventory value
    def get(self):
        db = get_db()

        limit = request.args.get("limit", default=5, type=int) or 5
        limit = min(max(limit, 1), 100)
        by = (request.args.get("by", "quantity") or "quantity").strip().lower()
        if by not in {"quantity", "value"}:
            by = "quantity"
        
        sort_field = "inventory_value" if by == "value" else "quantity_num"
        
        pipeline = [
            {
                "$addFields": {
                    "price_num": {
                        "$convert": {"input": "$price", "to": "double", "onError": 0, "onNull": 0}
                    },
                    "quantity_num": {
                        "$convert": {"input": "$quantity", "to": "int", "onError": 0, "onNull": 0}
                    },
                }
            },
            {
                "$addFields": {
                    "inventory_value": {
                        "$multiply": ["$price_num", "$quantity_num"]
                    }
                }
            },
            {"$sort": {sort_field: -1, "created_at": -1}},
            {"$limit": limit},
            {
                "$project": {
                    "_id": 1,
                    "name": 1,
                    "price": "$price_num",
                    "quantity": "$quantity_num",
                    "inventory_value": {"$round": ["$inventory_value", 2]},
                    "created_at": 1,
                    "updated_at": 1
                }
            },
        ]
        
        items = [_serialize_product(p) for p in db.products.aggregate(pipeline)]
        
        return{
            "metric": by,
            "limit": limit,
            "items": items
        }, 200

# Resource class for Bulk writing products (e.g., POST /products/bulk)
class ProductBulk(Resource):
    # POST /products/bulk
    def post(self):
        db = get_db()
        payload = request.get_json(silent=True)

        if payload is None:
            return {"error": "Invalid or missing JSON body"}, 400

        items = payload.get("items") if isinstance(payload, dict) else payload
        if not isinstance(items, list) or len(items) == 0:
            return {"error": "Body must be a non-empty list or {'items': [...]}"}, 400

        products = []
        errors = []
        now = datetime.now(timezone.utc)

        for i, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append({"index": i, "error": "Each item must be an object"})
                continue

            name = str(item.get("name", "")).strip()
            price = item.get("price")
            quantity = item.get("quantity")

            # Validate name
            if not name:
                errors.append({"index": i, "error": "name is required and cannot be empty"})
                continue

            # Validate price
            if price is None:
                errors.append({"index": i, "error": "price is required"})
                continue
            try:
                price = float(price)
                if price < 0:
                    errors.append({"index": i, "error": "price cannot be negative"})
                    continue
            except (TypeError, ValueError):
                errors.append({"index": i, "error": "price must be a valid number"})
                continue

            # Validate quantity
            if quantity is None:
                errors.append({"index": i, "error": "quantity is required"})
                continue
            try:
                quantity = int(quantity)
                if quantity < 0:
                    errors.append({"index": i, "error": "quantity cannot be negative"})
                    continue
            except (TypeError, ValueError):
                errors.append({"index": i, "error": "quantity must be a valid integer"})
                continue

            # Valid doc
            products.append({
                "name": name,
                "price": price,
                "quantity": quantity,
                "created_at": now,
                "updated_at": now,
            })

        # If there are errors, return them
        if errors:
            return {
                "error": "Validation failed for some items",
                "invalid_count": len(errors),
                "valid_count": len(products),
                "errors": errors
            }, 400

        # Insert valid products
        result = db.products.insert_many(products, ordered=False)

        return {
            "message": "Products created successfully",
            "inserted_count": len(result.inserted_ids),
            "inserted_ids": [str(_id) for _id in result.inserted_ids]
        }, 201

class ProductBulkUpdate(Resource):
     # PATCH /products/bulk-update
    # body: { "items": [ { "_id": "...", "name": "...", "price": 99, "quantity": 3 } ], "upsert": false }
    def patch(self):
        db = get_db()
        body = request.get_json(silent=True) or {}
        items = body.get("items")
        upsert = bool(body.get("upsert", False))
        
        if not isinstance(items,list) or not items:
            return{"error" : "items must be a non-empty array"},400
        
        operations = []
        errors = []
        
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append({"index": i, "error" : "item must be an object"})
                continue
            
            object_id = _parse_object_id(item.get("_id"))
            if not object_id:
                errors.append({"index": i, "error" : "_id is required and must be valid "})
                continue
            
            update_fields = {}
            if "name" in item:
                name = str(item["name"]).strip()
                if not name:
                    errors.append({"index": i, "error": "name cannot be empty"})
                    continue
                update_fields["name"] = name
            
            if "price" in item:
                try:
                    price = float(item["price"])
                    if price < 0:
                        raise ValueError
                    update_fields["price"] = price
                except (TypeError, ValueError):
                    errors.append({"index": i, "error": "price must be a non-negative number"})
                    continue
            
            if "quantity" in item:
                try:
                    quantity = int(item["quantity"])
                    if quantity < 0:
                        raise ValueError
                    update_fields["quantity"] = quantity
                except (TypeError, ValueError):
                    errors.append({"index": i, "error": "quantity must be a non-negative integer"})
                    continue
            
            if not update_fields:
                errors.append({"index": i, "error": "No valid fields to update"})
                continue
            
            update_fields["updated_at"] = datetime.now(timezone.utc)
            operations.append(UpdateOne({"_id": object_id}, {"$set": update_fields}, upsert=upsert))
            
            if not operations:
                return {"error": "No valid updates to perform", "errors": errors}, 400
            
            result =  db.products.bulk_write(operations,ordered=False)
            
            return{
                "message": "Bulk update completed",
                "matched_count": result.matched_count,
                "modified_count": result.modified_count,
                "upserted_count": result.upserted_count,
                "invalid_count" : len(errors),
                "errors": errors
            }, 200

class ProductBulkDelete(Resource):
    # DELETE /products/bulk-delete
    # body: { "ids": ["<id1>", "<id2>"] }
    def delete(self):
        db = get_db()
        body = request.get_json(silent=True) or {}
        ids = body.get("ids")
        
        if not isinstance(ids, list) or not ids:
            return {"error": "ids must be a non-empty array"}, 400
        
        valid_ids = []
        invalid_ids = []
        
        for raw_id in ids:
            object_id = _parse_object_id(raw_id)
            if object_id:
                valid_ids.append(object_id)
            else:
                invalid_ids.append(raw_id)
        
        if not valid_ids:
            return {"error": "No valid IDs provided", "invalid_ids": invalid_ids}, 400
        
        result = db.products.delete_many({"_id": {"$in": valid_ids}})
        
        return {
            "message": "Bulk delete completed",
            "requested_count": len(ids),
            "deleted_count": result.deleted_count,
            "invalid_ids": invalid_ids
        },200