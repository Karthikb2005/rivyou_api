# Rivyou Product Search API

A Django REST API with JWT authentication and a 3-tier relevance ranking search engine.

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure PostgreSQL (optional — SQLite works for dev)
In `config/settings.py`, replace the `DATABASES` block:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'rivyou_db',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 3. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Load product data
```bash
python manage.py load_products --csv products_data.csv
```

### 5. Start the server
```bash
python manage.py runserver
```

---

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login and get JWT token |
| POST | `/api/auth/logout` | Logout |

**Register example:**
```json
POST /api/auth/register
{
  "username": "john",
  "email": "john@example.com",
  "password": "securepass123"
}
```

**Login example:**
```json
POST /api/auth/login
{
  "username": "john",
  "password": "securepass123"
}
```
Response includes `"token"` — use it in all protected requests:
```
Authorization: Bearer <token>
```

---

### Products (all require Authorization header)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/products/search?q=smartphone&limit=20` | Ranked search |
| GET | `/api/products/<id>` | Get product by ID |
| GET | `/api/products/category/Smartphones` | List by category |
| POST | `/api/products/` | Create product (admin only) |

**Search query params:**
- `q` (required) — search keyword
- `limit` (optional, default 20) — results per page
- `page` (optional, default 1) — page number
- `category_filter` (optional) — restrict to category

**Search response:**
```json
{
  "query": "smartphone",
  "total_results": 430,
  "page": 1,
  "limit": 20,
  "results": [
    {
      "id": 5,
      "product_name": "Samsung Galaxy S24",
      "category": "Smartphones",
      "tags": ["5g", "camera"],
      "relevance_score": 0.95,
      "rank_reason": "Category match"
    },
    {
      "id": 450,
      "product_name": "USB-C Fast Charger",
      "category": "Chargers",
      "tags": ["fast-charging", "smartphone"],
      "relevance_score": 0.59,
      "rank_reason": "Tag match (smartphone)"
    }
  ]
}
```

---

## Ranking Logic

The search engine uses a **3-tier system**:

| Tier | Condition | Score Range | Reason |
|------|-----------|-------------|--------|
| 1 | Category contains query | 0.80 – 1.00 | "Category match" |
| 2 | Tags contain query (no cat match) | 0.40 – 0.79 | "Tag match (…)" |
| 3 | Name or description contains query | 0.10 – 0.39 | "Name match" / "Description match" |

Within each tier, products are sub-sorted by match quality.

---

## Run Tests
```bash
python manage.py test products --verbosity=2
```
10 tests covering: tier ordering, score ranges, case-insensitivity, partial matching, empty results, category filter.
