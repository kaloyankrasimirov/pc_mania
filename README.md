# PC Build, Tuning & Benchmark Registry (`pc_mania`)

A Django web application for PC enthusiasts to catalog hardware components, showcase custom PC builds, document overclocking/undervolting tuning profiles, and log benchmark results.

## Live Demo

- **URL:** http://13.61.24.148
- **Hosting:** AWS EC2 (Ubuntu, Gunicorn, Nginx, PostgreSQL)

## Features

- **User Accounts & Profiles:** Registration, authentication, and editable user profiles with custom avatars.
- **PC Builds:** Create, edit, and delete builds with category-based component selection, public/private visibility, build photos (list thumbnails and full-size modal view), search, and sorting.
- **Hardware Catalog (Components):** Shared database of PC parts (CPU, GPU, Motherboard, RAM, Storage, Cooler, PSU, Case) with TDP and specification summaries.
- **Tuning Profiles:** Document custom CPU/GPU overclocking, undervolting, and cooling/fan-curve configurations.
- **Benchmarks:** Track and compare performance benchmark scores tied to builds.
- **Custom Error Pages:** Styled `404` and `500` error handlers for production.

## Tech Stack

- **Backend:** Python, Django
- **Database:** PostgreSQL
- **Frontend:** Django Templates, Bootstrap 5, Custom CSS
- **Media Handling:** Pillow

## Project Structure

- `accounts` — User authentication and profile management
- `builds` — PC build CRUD, filtering, and photo uploads
- `components` — Shared hardware component catalog
- `tuning` — Overclocking and tuning profiles
- `benchmarks` — Benchmark logs and results
- `common` — Base templates, shared layout, and custom error pages

## Local Setup

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd pc_mania
```

### 2. Create and activate a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy `.env.example` to `.env` and fill in your local settings:
```bash
cp .env.example .env
```

Required variables:
- `SECRET_KEY`
- `DEBUG`
- `ALLOWED_HOSTS`
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`

### 5. Run migrations and start the server
Make sure your PostgreSQL instance is running, then:
```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The app will be available at `http://127.0.0.1:8000/`.

## Running Tests

```bash
python manage.py test
```