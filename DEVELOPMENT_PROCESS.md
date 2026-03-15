# Development Process: Django CRUD Web Service (MySQL + XML)

This document records the full development process for the CRUD web service: project setup, database configuration, CRUD operations, XML request/response handling, API testing, and verification of data in MySQL.

---

## 1. Project Setup

### 1.1 Create Virtual Environment and Install Dependencies

```powershell
cd c:\Users\Dionne\Documents\Rin
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Dependencies (requirements.txt):**

- `Django>=4.2,<5` – Web framework
- `mysqlclient>=2.2,<3` – MySQL adapter for Django
- `defusedxml>=0.7.1` – Safe XML parsing (no JSON used)

### 1.2 Project Structure

```
Rin/
├── config/                 # Django project config
│   ├── settings.py         # MySQL and app settings
│   ├── urls.py             # Root URLconf → api/
│   ├── wsgi.py
│   └── asgi.py
├── items/                  # CRUD app
│   ├── models.py          # Item model (name, description, quantity, timestamps)
│   ├── views.py           # CRUD views (XML in/out)
│   ├── urls.py            # API routes
│   ├── xml_utils.py       # XML parse/build helpers
│   ├── admin.py
│   └── migrations/
├── manage.py
├── requirements.txt
└── DEVELOPMENT_PROCESS.md  # This file
```

---

## 2. Database Configuration (MySQL)

### 2.1 Create MySQL Database

In MySQL (MySQL Workbench or command line):

```sql
CREATE DATABASE rin_crud_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Optional: create a dedicated user:

```sql
CREATE USER 'rin_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON rin_crud_db.* TO 'rin_user'@'localhost';
FLUSH PRIVILEGES;
```

### 2.2 Django Settings (config/settings.py)

MySQL is configured in `DATABASES`:

- **ENGINE:** `django.db.backends.mysql`
- **NAME:** database name (default: `rin_crud_db`)
- **USER / PASSWORD / HOST / PORT:** set via environment variables or defaults

Override with environment variables (optional):

- `MYSQL_DATABASE` – database name  
- `MYSQL_USER` – user  
- `MYSQL_PASSWORD` – password  
- `MYSQL_HOST` – host (default `localhost`)  
- `MYSQL_PORT` – port (default `3306`)

Example (PowerShell):

```powershell
$env:MYSQL_USER = "rin_user"
$env:MYSQL_PASSWORD = "your_password"
$env:MYSQL_DATABASE = "rin_crud_db"
```

### 2.3 Run Migrations

```powershell
python manage.py migrate
```

This creates the `items_item` table in MySQL with fields: `id`, `name`, `description`, `quantity`, `created_at`, `updated_at`.

---

## 3. Model and Migrations

### 3.1 Item Model (items/models.py)

One model, **Item**, with more than three fields:

| Field        | Type             | Notes                    |
|-------------|------------------|--------------------------|
| `id`        | BigAutoField     | Primary key (auto)       |
| `name`      | CharField(255)   | Required                 |
| `description` | TextField      | Optional, blank allowed   |
| `quantity`  | PositiveIntegerField | Default 0        |
| `created_at` | DateTimeField  | auto_now_add=True        |
| `updated_at` | DateTimeField  | auto_now=True            |

### 3.2 Migrations

- Initial migration: `items/migrations/0001_initial.py`
- Applied with: `python manage.py migrate`

---

## 4. CRUD Operations and XML Handling

**Rule:** All client requests that send a body **must** be XML. All server responses are **valid XML** (no JSON).

### 4.1 API Endpoints

| Method | Endpoint                    | Action   | Request Body   | Response     |
|--------|-----------------------------|----------|----------------|--------------|
| GET    | `/api/items/`               | List     | None           | XML          |
| POST   | `/api/items/create/`        | Create   | XML required   | XML          |
| GET    | `/api/items/<id>/`          | Retrieve | None           | XML          |
| PUT    | `/api/items/<id>/update/`   | Update   | XML required   | XML          |
| DELETE | `/api/items/<id>/delete/`   | Delete   | None           | XML          |

### 4.2 XML Request Format (Create and Update)

**Create (POST):**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<item>
  <name>Widget A</name>
  <description>High-quality widget</description>
  <quantity>10</quantity>
</item>
```

**Update (PUT):** Same structure; all fields inside `<item>` are optional (only provided fields are updated).

- **Headers:** `Content-Type: application/xml`

### 4.3 XML Response Format

**Success (list or single item):**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>success</status>
  <data>
    <item>
      <id>1</id>
      <name>Widget A</name>
      <description>High-quality widget</description>
      <quantity>10</quantity>
      <created_at>2025-03-15T12:00:00Z</created_at>
      <updated_at>2025-03-15T12:00:00Z</updated_at>
    </item>
  </data>
</response>
```

**Success (list):** `<data>` contains `<items>` with multiple `<item>` elements.

**Success (delete):**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>success</status>
  <message>Item deleted</message>
</response>
```

**Error:**

```xml
<?xml version="1.0" encoding="UTF-8"?>
<response>
  <status>error</status>
  <message>Item not found</message>
</response>
```

All responses use `Content-Type: application/xml; charset=utf-8`.

---

## 5. API Testing (Postman or Thunder Client)

Start the server:

```powershell
python manage.py runserver
```

Base URL: `http://127.0.0.1:8000`

### 5.1 Create (POST)

- **URL:** `http://127.0.0.1:8000/api/items/create/`
- **Method:** POST
- **Headers:** `Content-Type: application/xml`
- **Body (raw, XML):**

```xml
<item>
  <name>Test Item</name>
  <description>Created via Postman</description>
  <quantity>5</quantity>
</item>
```

**Expected:** Status 201, response XML with `<status>success</status>` and `<data><item>...</item></data>` containing the new item (including `id`).

### 5.2 Retrieve List (GET)

- **URL:** `http://127.0.0.1:8000/api/items/`
- **Method:** GET

**Expected:** Status 200, XML with `<data><items>` and one or more `<item>` elements.

### 5.3 Retrieve One (GET)

- **URL:** `http://127.0.0.1:8000/api/items/1/` (use an existing id)
- **Method:** GET

**Expected:** Status 200, XML with single `<item>` inside `<data>`.

### 5.4 Update (PUT)

- **URL:** `http://127.0.0.1:8000/api/items/1/update/`
- **Method:** PUT
- **Headers:** `Content-Type: application/xml`
- **Body (raw, XML):**

```xml
<item>
  <name>Updated Name</name>
  <description>Updated description</description>
  <quantity>20</quantity>
</item>
```

**Expected:** Status 200, XML with updated `<item>` in `<data>`.

### 5.5 Delete (DELETE)

- **URL:** `http://127.0.0.1:8000/api/items/1/delete/`
- **Method:** DELETE

**Expected:** Status 200, XML with `<status>success</status>` and `<message>Item deleted</message>`.

### 5.6 Error Handling Tests

1. **404 – Item not found**
   - GET `http://127.0.0.1:8000/api/items/99999/`
   - Expected: 404, XML `<status>error</status>`, `<message>Item not found</message>`.

2. **400 – Invalid or empty XML (Create)**
   - POST to `/api/items/create/` with body `not xml` or empty.
   - Expected: 400, XML error message.

3. **400 – Missing required field (Create)**
   - POST with `<item><description>No name</description></item>` (no `<name>`).
   - Expected: 400, XML message about missing/empty `name`.

4. **415 – Wrong Content-Type (Create/Update)**
   - POST or PUT with `Content-Type: application/json` and XML body.
   - Expected: 415, XML message that Content-Type must be application/xml.

---

## 6. Verification of Data in MySQL

After running create/update/delete through the API:

1. Connect to MySQL and select the database:
   ```sql
   USE rin_crud_db;
   ```

2. List items:
   ```sql
   SELECT * FROM items_item ORDER BY id;
   ```

3. Check one row (e.g. after create/update):
   ```sql
   SELECT id, name, description, quantity, created_at, updated_at
   FROM items_item WHERE id = 1;
   ```

4. After delete, confirm the row is gone:
   ```sql
   SELECT * FROM items_item WHERE id = 1;
   ```

This confirms that create, read, update, and delete are correctly persisted in the MySQL backend.

---

## 7. Summary Checklist

- [x] Django project created and configured  
- [x] MySQL set as backend in `config/settings.py`  
- [x] At least one model (Item) with three or more fields  
- [x] Migrations created and applied (`python manage.py migrate`)  
- [x] Full CRUD: Create, Read (list + one), Update, Delete  
- [x] Client requests with body sent in XML; Content-Type application/xml  
- [x] All server responses in valid XML (no JSON)  
- [x] Error handling (404, 400, 415) returning XML  
- [x] API testable via Postman or Thunder Client  
- [x] Data verification in MySQL (SELECT on `items_item`)

---

## Quick Start (After MySQL and DB Creation)

```powershell
cd c:\Users\Dionne\Documents\Rin
.\venv\Scripts\Activate.ps1
# Set MYSQL_* env vars if not using defaults
python manage.py migrate
python manage.py runserver
```

Then use Postman or Thunder Client with the examples in Section 5.
