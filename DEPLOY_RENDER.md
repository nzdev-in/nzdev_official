# Deploy NZDEV on Render (free) + Neon + Brevo

## 0. Before you push to GitHub
```bash
python manage.py makemigrations core      # if you have not since the last update
git add -A && git commit -m "Render ready"   # MUST include core/migrations/*.py
```
`.env` and `db.sqlite3` must NOT be committed (they are in .gitignore).

## 1. Neon (database)
Create a project, then copy the **pooled** connection string (the host contains `-pooler`). Keep `?sslmode=require`.

## 2. Brevo (email)
1. Create a Brevo account, then add and verify your sender address (Senders, Domains & Dedicated IPs).
2. SMTP & API -> API keys -> create a key. This is `BREVO_API_KEY` (NOT an SMTP key).
3. Set `DEFAULT_FROM_EMAIL` to the verified sender, e.g. `NZDEV <sender@yourdomain>`.
Note: Render's free plan blocks SMTP, so this site uses Brevo's HTTPS API instead.

## 3. Render
New -> Blueprint -> pick your GitHub repo (it reads render.yaml). Fill the prompted values:
DATABASE_URL, BREVO_API_KEY, DEFAULT_FROM_EMAIL, LEAD_NOTIFY_EMAIL, DJANGO_SUPERUSER_*.
Add the WHATSAPP_* / NZCHAT_* values later in Environment when you have them.
Each deploy runs build.sh: install, collectstatic, migrate, seed_content, ensure_admin.

## 4. Keep it awake
Render free sleeps after 15 minutes without traffic. Create an HTTP(S) monitor in an uptime
service (UptimeRobot, cron-job.org, ...) for:
    https://YOUR-SERVICE.onrender.com/healthz/     every 5 minutes
This endpoint does not touch the database, so it does not keep Neon awake or burn its quota.
Use /healthz/?db=1 for an occasional deeper check. Free instances get 750 hours per month, enough for ONE service 24/7.

## 5. After the first deploy
Open /admin/, sign in, fill Site settings (public email, phone, social links, notify email).
Send a test message from /contact/ and check Admin -> Leads: the status columns show Sent / Failed (with the error) / Skipped.
