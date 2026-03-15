# Django CRUD Web Service (MySQL + XML)

A CRUD web service built with **Django** and **MySQL**. All client requests with a body must be sent in **XML**; all server responses are **valid XML** (no JSON).

## Requirements

- Python 3.10+
- MySQL server (database created; see below)
- Virtual environment (recommended)

## Quick Start

1. **Create and activate virtual environment**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Create MySQL database**
   ```sql
   CREATE DATABASE rin_crud_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
   Set `MYSQL_USER`, `MYSQL_PASSWORD` (and optionally `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`) if not using defaults.

3. **Run migrations**
   ```powershell
   python manage.py migrate
   ```

4. **Start server**
   ```powershell
   python manage.py runserver
   ```

5. **Test API**  
   Use Postman or Thunder Client; import `postman_collection.json` for ready-made requests. Base URL: `http://127.0.0.1:8000/api/`.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/items/` | List all items |
| POST | `/api/items/create/` | Create item (XML body) |
| GET | `/api/items/<id>/` | Get one item |
| PUT | `/api/items/<id>/update/` | Update item (XML body) |
| DELETE | `/api/items/<id>/delete/` | Delete item |

## Documentation

- **[DEVELOPMENT_PROCESS.md](DEVELOPMENT_PROCESS.md)** – Full development process: setup, MySQL configuration, CRUD, XML request/response formats, Postman/Thunder Client testing, and MySQL verification.
