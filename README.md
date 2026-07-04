# PulseNotify

Flight price monitoring backend built with Django, Django REST Framework, Celery, Redis, and PostgreSQL.

Users set price alerts for routes (e.g. DEL-BOM). Celery Beat checks prices every 60 seconds via an internal mock price feed and fires notifications when a threshold is hit.

## Prerequisites

- Python 3.11+
- Docker and Docker Compose

## Setup

1. **Clone the repository and create a virtual environment**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. **Configure environment**

```bash
cp .env.example .env
```

Edit `.env` if needed. Defaults work with the Docker Compose services below.

3. **Start PostgreSQL and Redis**

```bash
docker compose up -d
```

4. **Run migrations**

```bash
python manage.py migrate
```

5. **Create a superuser (optional, for Django admin)**

```bash
python manage.py createsuperuser
```

## Running the Application

PulseNotify requires **three processes** running at the same time:

**Terminal 1 — Django development server**

```bash
source venv/bin/activate
python manage.py runserver
```

**Terminal 2 — Celery worker**

```bash
source venv/bin/activate
celery -A pulsenotify worker --loglevel=info
```

**Terminal 3 — Celery Beat scheduler**

```bash
source venv/bin/activate
celery -A pulsenotify beat --loglevel=info
```

Within 60 seconds of creating an active alert, `check_prices` runs in Beat and `send_notification` tasks appear in the worker when a price drops below the threshold.

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register/` | Public | Register and receive JWT |
| POST | `/api/auth/login/` | Public | Login and receive JWT |
| POST | `/api/alerts/` | JWT | Create a price alert |
| GET | `/api/alerts/` | JWT | List current user's alerts |
| DELETE | `/api/alerts/<id>/` | JWT | Deactivate an alert |
| GET | `/api/flights/price/?route=DEL-BOM` | Public | Mock price feed |
| GET | `/api/admin/summary/` | JWT (Admin) | Platform statistics |

### Mock routes

- `DEL-BOM` (₹3,000 – ₹7,000)
- `BLR-HYD` (₹1,500 – ₹4,000)
- `DEL-BLR` (₹4,000 – ₹9,000)
- `BOM-GOA` (₹2,000 – ₹5,000)

### Admin access

Set a user's role to `admin` in the database (via PGAdmin or Django shell):

```python
from django.contrib.auth.models import User
user = User.objects.get(username='alice')
user.profile.role = 'admin'
user.profile.save()
```

## Tests

```bash
python manage.py test
```

## Project Structure

```
pulsenotify/
  settings/
    base.py          # Shared config (Celery, JWT, apps)
    local.py         # Local development
    production.py    # Production overrides
pulse/
  models.py          # UserProfile, PriceAlert, NotificationLog
  signals.py         # Auto-create UserProfile on User creation
  tasks.py           # check_prices, send_notification
  permissions.py     # IsAdminUser
  views.py           # All API endpoints
  tests.py           # Unit tests
```

## Postman

Import `PulseNotify.postman_collection.json` for all API test scenarios.
