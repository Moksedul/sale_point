# Sale Point

## Configure Django

Django reads the secret key, debug flag, allowed hosts, database settings, and file paths from `.env` next to `manage.py`. Existing environment variables take precedence.

For a new local setup, run this once in PowerShell from the project root. It creates a Git-ignored `.env` and leaves any existing file untouched.

```powershell
$key = python -c "import secrets; print(secrets.token_urlsafe(50))"
(Get-Content .env.example) -replace '^SECRET_KEY=$', "SECRET_KEY=$key" |
    Out-File -FilePath .env -Encoding ascii -NoClobber
```

The [example file](.env.example) enables debugging for local development. For deployment, use a separate private key, set `DEBUG=False`, and list the hostnames in `ALLOWED_HOSTS` separated by commas, such as `example.com,www.example.com`.

SQLite is the default. Relative paths in `DB_NAME` start at the project root, so `DB_NAME=db.sqlite3` uses the existing file next to `manage.py`. Leave `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` blank for SQLite.

For a database server, install its Python driver, set `DB_ENGINE` to the Django backend (for example, `django.db.backends.postgresql`), and fill in the database name and connection details.

With `DEBUG=True`, Django serves static files directly from installed apps at `STATIC_URL` (default `/static/`) without running `collectstatic`. It serves uploads from `MEDIA_ROOT` (default `media/`) at `MEDIA_URL` (default `/media/`).

With `DEBUG=False`, run `python manage.py collectstatic --noinput` and configure your web server to serve `STATIC_ROOT` (default `staticfiles/`) at `STATIC_URL` and `MEDIA_ROOT` at `MEDIA_URL`. Both directories can use absolute paths or paths relative to the project root.

## Run the client demo

Set `DEMO_CASHIER_PASSWORD` in `.env` or the deployment environment before seeding to enable the `cashier` login. If omitted, the seeded cashier has no usable password.

SQLite files stay on your machine. To create a fresh local demo, run these commands in the project's Python environment.

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Open [Sale Point](http://127.0.0.1:8000/) and sign in as `demo` with password `DemoOnly-2026!`. The seed command creates 168 products across 15 categories, 850 fictional customers, 8 suppliers, purchases, expenses and 365 days of orders in BDT.

## Walkthrough

1. Open [Dashboard](http://127.0.0.1:8000/dashboard/) and select **Last 12 months** to see sales, purchases, expenses and profit.
2. In **Sales → New Order**, enter `01999000101` and leave the phone field to load Samira Chowdhury. Add `DEMO-100001` (Nova X5 smartphone) and `DEMO-100008` (Volt USB-C cable) using the barcode field.
3. In **Sales → Orders List**, open an order to show payment details. Choose a pending order and note the product quantities.
4. Compare **Stock → Inventory (History)** before and after confirming the pending order.

To regenerate the demo, run `python manage.py seed_demo_data --reset`. This clears all rows, including accounts and business settings, before loading the new sample data.
