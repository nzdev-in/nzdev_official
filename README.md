# NZDEV website (stage 2: full rebuild)

Django 5.2 · admin-editable content · PostgreSQL-ready · SMTP email with retries · dark/light mode · one-click translation.

## 1. Run locally
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                  # then edit SECRET_KEY etc.
python manage.py makemigrations core                  # FIRST TIME ONLY, then commit core/migrations/
python manage.py migrate
python manage.py seed_content                         # starter services + draft legal pages
python manage.py createsuperuser
python manage.py test                                 # run the test-suite
python manage.py runserver
```
Open `/admin/` → **Site settings** and fill in public email, phone, social links and the private **notify email**. Anything left blank is not shown on the site.

## 2. What you manage in /admin
Site settings · Divisions (tick *Active* to show one) · Services · Case studies · Newsroom posts · Jobs · Leadership · Offices · Legal pages · Leads & Applications.

Adding a future division = add a **Division** in admin, tick Active. No code change.

## 3. Email
* Every enquiry/application is **saved first**, then emailed in the background. A failed email never loses a lead (see *Email status* in admin; use the *Retry* action).
* Configure any SMTP provider with the `EMAIL_*` variables. Test on the live server: `python manage.py test_email you@example.com`
* Optional safety net, run on a schedule: `python manage.py send_pending_emails`
* **Phase 1 (no domain):** set `LEAD_NOTIFY_EMAIL` (or the notify email in admin) and use a provider that lets you verify a single sender address. Keep `SEND_CONFIRMATIONS=False`.
* **Phase 2 (own domain):** verify the domain with your provider (SPF, DKIM, DMARC DNS records), set `DEFAULT_FROM_EMAIL` to an address on that domain, then set `SEND_CONFIRMATIONS=True`.

## 4. Deploy (Heroku-style hosts)
Set env vars: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` (https URLs), `DATABASE_URL` (PostgreSQL), plus the `EMAIL_*` values. The Procfile runs migrations on release. Run `python manage.py seed_content` once, and `createsuperuser` once.

## 5. Before launch
* Replace the three **DRAFT** legal pages with lawyer-reviewed text.
* Never commit `.env`.
