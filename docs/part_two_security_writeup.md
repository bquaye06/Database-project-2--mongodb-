# Part Two — Security Analysis (NoSQL / MongoDB)

## 1) Introduction to NoSQL and MongoDB Security Context
NoSQL databases are designed for flexible schemas and horizontal scaling. MongoDB stores data as BSON documents and is commonly used for web APIs due to fast development and flexible structures. This flexibility introduces security concerns if input validation, access control, and deployment hardening are weak.

In this project, MongoDB Atlas is used as the managed data platform, and a Flask REST API is used as the application layer. The API exposes CRUD, aggregation, filtering, pagination, and bulk operations. Security must therefore be addressed at multiple layers:
- application input and request handling,
- database authentication and authorization,
- network exposure and TLS,
- operational monitoring and auditing.

---

## 2) Main Attack Types Relevant to This Project

### 2.1 NoSQL Injection
NoSQL injection occurs when user-provided data is interpreted as query operators (e.g., `$ne`, `$gt`, `$where`) rather than treated as plain values.

**Example risk:**
- If untrusted JSON is passed directly into a MongoDB query, an attacker could alter query logic.
- Example payload patterns: `{ "name": { "$ne": null } }`.

**Project relevance:**
- Endpoints like `GET /products` and `PATCH /products/<id>` accept user input and build queries.

### 2.2 Broken Access Control / Over-Privileged Data Access
If API endpoints are publicly accessible without role checks and if DB users have broad privileges, unauthorized reads/writes can occur.

**Project relevance:**
- API currently focuses on assignment functionality and does not yet implement user auth/roles.

### 2.3 Network Exposure Misconfiguration
If Atlas network access is too broad (e.g., `0.0.0.0/0`) and credentials are weak/compromised, risk increases.

**Project relevance:**
- During development, broad IP allowlists may be used for convenience.

### 2.4 Credential Leakage
Exposed MongoDB URI credentials in `.env`, logs, screenshots, or repo history can lead to compromise.

### 2.5 Denial of Service (DoS) via Expensive Queries
Unbounded queries, missing limits, and expensive regex patterns can degrade performance.

**Project relevance:**
- `GET /products` supports filtering/sorting/pagination; if not bounded, large scans could occur.

### 2.6 Inadequate Transport Security
Without TLS, data in transit can be intercepted. Atlas and PyMongo should enforce TLS.

---

## 3) Security Controls Implemented in This Project

### 3.1 Input Validation and Type Coercion
- API validates numeric types for `price` and `quantity`.
- Object IDs are parsed using controlled conversion (`ObjectId`) with invalid input rejection.
- Query params and pagination bounds are constrained (`page >= 1`, `1 <= limit <= 100`).

**Security impact:** reduces injection surface and malformed request abuse.

### 3.2 Controlled Query Construction
- Filter fields are built explicitly (e.g., `name`, price/quantity ranges).
- Sort fields are allowlisted (`name`, `price`, `quantity`, `created_at`, `updated_at`).

**Security impact:** prevents arbitrary query/operator injection through unrestricted field/operator input.

### 3.3 TLS and Managed DB Connectivity
- Atlas connection uses TLS and CA verification in the MongoDB client setup.

**Security impact:** protects data in transit and reduces MITM risk.

### 3.4 Indexing and Query Efficiency Controls
- Indexes created for common filter/sort fields and text search.
- Query planning validated using `explain("executionStats")` with `IXSCAN`.

**Security impact:** helps resist query-based resource exhaustion and improves availability.

### 3.5 Least-Privilege Direction (Recommended/Expected)
- DB user should be scoped to application DB and required actions only.
- Administrative privileges should not be used by app runtime.

---

## 4) Gaps / Remaining Risks

1. **No authentication/authorization at API layer yet**
   - Current endpoints can be used by any caller with network access.

2. **Potentially broad Atlas allowlist in development**
   - `0.0.0.0/0` is convenient but higher risk if left enabled.

3. **No rate limiting and abuse controls**
   - Repeated requests could still stress app/database.

4. **No audit trail for data mutations**
   - Change attribution (who changed what) is limited.

5. **Secrets handling maturity**
   - `.env` use is standard in dev, but production should use a secrets manager.

---

## 5) Mitigation Plan (Practical Next Improvements)

## 5.1 Access Control
- Add API authentication (JWT/session-based) and role checks.
- Restrict modification endpoints to authorized users.

## 5.2 Network Hardening
- Replace broad allowlist with fixed egress IP or trusted CIDR.
- Keep `0.0.0.0/0` only for short-term development.

## 5.3 Secret Management
- Rotate database credentials periodically.
- Move secrets from local `.env` to secure secret storage in production.

## 5.4 Abuse Protection
- Add request rate limiting.
- Add request body size caps and stricter regex controls.

## 5.5 Monitoring and Audit
- Enable Atlas alerts and auditing where available.
- Log failed auth attempts and suspicious request patterns.

---

## 6) Security Testing Evidence You Can Include
- Invalid ObjectId rejected with `400`.
- Invalid payload types rejected for create/update/bulk requests.
- Pagination limits enforced.
- `db.products.getIndexes()` output.
- `explain("executionStats")` showing `IXSCAN`.
- Atlas TLS connection success.

---

## 7) Conclusion
This project demonstrates a practical baseline security posture for a student Flask + MongoDB API: validated inputs, controlled query construction, secure transport, and indexed query paths. The main remaining improvements are authentication/authorization, tighter network policies, and stronger operational security practices (monitoring, secrets lifecycle, and abuse controls).

---

## 8) Suggested References (replace/format per your citation style)
- MongoDB Documentation — Security Checklist and Atlas Security Guidance.
- OWASP — NoSQL Injection guidance.
- NIST SP 800-53 / CIS Controls (for baseline security controls).
- Flask Documentation — Production deployment and security considerations.
