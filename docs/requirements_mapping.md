# Database Project Work 2 — Requirements Mapping (1–17)

## Project Info
- **Project title:** Inventory Management API (Flask + MongoDB Atlas)
- **Repository/workspace:** `Database project 2 (mongodb)`
- **Main app entry:** `run.py`
- **Primary API file:** `app/api/products.py`
- **Mongo connection file:** `app/db/mongo.py`
- **Index script:** `app/scripts/init_indexes.py`

## Endpoints Implemented (Quick Reference)
- `GET /products` (filters, sorting, pagination)
- `POST /products` (create one product)
- `GET /products/<product_id>`
- `PATCH /products/<product_id>`
- `DELETE /products/<product_id>`
- `GET /products/stats` (aggregation summary)
- `GET /products/top` (top N by quantity/value)
- `POST /products/bulk` (bulk insert)

---

## Requirement-by-Requirement Evidence

> Fill each section with a short proof paragraph + screenshot/Postman evidence.

### Requirement 1
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 2
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 3
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 4
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 5
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 6
- **Requirement statement:** _[Paste exact requirement text — Bulk writing]_
- **Implemented in:** `POST /products/bulk`, `app/api/products.py`
- **How it was done:** Bulk product creation uses list input (`items`) and inserts multiple docs in one operation.
- **Evidence:** _[Postman request/response screenshot for bulk insert]_
- **Status:** ✅

### Requirement 7
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 8
- **Requirement statement:** _[Paste exact requirement text — Indexing]_
- **Implemented in:** `app/scripts/init_indexes.py`
- **How it was done:** Created indexes on `name`, `price`, `quantity`, `created_at`, `updated_at`, and text index on `name`.
- **Evidence:** `db.products.getIndexes()` and `explain("executionStats")` output showing `IXSCAN`.
- **Status:** ✅

### Requirement 9
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 10
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 11
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 12
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 13
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 14
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 15
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 16
- **Requirement statement:** _[Paste exact requirement text]_
- **Implemented in:** _[file/function/endpoint]_
- **How it was done:** _[2–4 lines]_
- **Evidence:** _[Postman screenshot / output / Mongo shell result]_
- **Status:** ✅ / ⚠️ / ❌

### Requirement 17
- **Requirement statement:** _[Paste exact requirement text — Documentation]_
- **Implemented in:** `docs/requirements_mapping.md`, `docs/part_two_security_writeup.md`
- **How it was done:** Produced implementation mapping, test evidence guidance, and security analysis draft.
- **Evidence:** _[Attach these docs in submission]_
- **Status:** ✅

---

## Testing Evidence Checklist
- [ ] `GET /products` with filters (`name`, `min_price`, `max_price`, `min_quantity`, `max_quantity`)
- [ ] `GET /products` sorting (`sort_by`, `order`)
- [ ] `GET /products` pagination (`page`, `limit`)
- [ ] `POST /products` single create
- [ ] `PATCH /products/<id>` update
- [ ] `DELETE /products/<id>` delete
- [ ] `GET /products/stats`
- [ ] `GET /products/top?limit=5&by=quantity`
- [ ] `GET /products/top?limit=5&by=value`
- [ ] `POST /products/bulk`
- [ ] `python -m app.scripts.init_indexes`
- [ ] `db.products.getIndexes()`
- [ ] `explain("executionStats")` output with `IXSCAN`

## Submission Attachments Checklist
- [ ] Postman collection export
- [ ] Screenshots of successful requests
- [ ] MongoDB index evidence screenshots
- [ ] This requirements mapping document
- [ ] Part Two security write-up
