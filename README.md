# Community Library & Book Exchange Hub (`book_exchange`)

Peer-to-peer textbook and study-resource exchange platform for postgraduate housing residents.

## Features
- **Resident Accounts & Profile Avatars**: Signup, Login, Logout, and avatar upload/replacement with strict JPG/PNG/WEBP and 2 MB size validation.
- **Book Catalog & Status Badges**: Filterable catalog with dynamic `Available`, `Reserved`, and `Borrowed` badges and 6-per-page Django pagination (with safe handling of invalid/out-of-range `?page=` parameters).
- **Book CRUD & Ownership Enforcement**: Authenticated residents can create, view, edit, and delete listings via Django ORM; edits/deletes are restricted to the listing owner.
- **Validated Book & Borrow Inquiry Forms**: Client-side and server-side validation for ISBN-10/ISBN-13 check digits, edition/copy bounds, availability status, and borrow request duration.

## Local Setup
```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_books
python manage.py runserver
```

Sample resident accounts (password: `HubPass123!`):
- `kavya_b`
- `aditya_m`

## Running Tests
```bash
python manage.py test
```

## Production Hosting (`DEBUG=False`)
Configure environment variables from `.env.example`:
- `DJANGO_DEBUG=False`
- `DJANGO_SECRET_KEY=<strong-random-key>`
- `DJANGO_ALLOWED_HOSTS=your-app.onrender.com`
- `CSRF_TRUSTED_ORIGINS=https://your-app.onrender.com`
- `DJANGO_SERVE_MEDIA=True` (with persistent storage path via `DJANGO_MEDIA_ROOT` / `DJANGO_DB_PATH` if desired)

Then run:
```bash
python manage.py collectstatic --noinput
python manage.py migrate
gunicorn book_exchange.wsgi:application
```
