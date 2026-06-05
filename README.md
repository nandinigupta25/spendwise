<h1 align="center">◈ SpendWise — Expense Tracker with Insights</h1>

<p align="center">A full-stack Django app to log expenses and actually understand them — category breakdowns, month-over-month change, your biggest category, a 6-month trend, and CSV import/export.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Django-5-092E20?style=for-the-badge&logo=django&logoColor=white" />
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Chart.js-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
</p>

---

## 📸 Preview
<p align="center"><img src="docs/preview.png" alt="SpendWise dashboard" width="800"></p>

> _Add a dashboard screenshot here once it's running._

---

## ✨ Features

- 🔐 **User accounts** — register / login / logout; every user sees only their own data.
- 📝 **Full CRUD** for expenses (amount, category, description, payment method, date).
- 📊 **Insights dashboard:**
  - This-month total with **% change vs last month**
  - **Biggest category** this month + a plain-English insight line
  - Average spend per day
  - **Doughnut chart** of spending by category
  - **6-month bar chart** trend
- 🔎 **Search & filter** by description or category, with a live filtered total.
- 📤 **CSV export** — download all your expenses.
- 📥 **CSV import** — bulk-add from a CSV (validates rows, skips bad ones, maps category names).
- 🇮🇳 UPI / Card / Cash payment methods; ₹ currency (configurable).
- 📱 Responsive design + Django admin.

---

## 🧰 Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Django 5 (class-based views) |
| Database | SQLite (default) · MySQL-ready |
| Frontend | Django templates + custom CSS |
| Charts | Chart.js |
| Static | WhiteNoise |

---

## 🚀 Getting Started

Needs **Python 3.10+**.

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # optional: ~150 sample expenses (demo / demopass123)
python manage.py createsuperuser # optional admin
python manage.py runserver
```
Open **http://127.0.0.1:8000**.

---

## 📥 CSV Format
```
date,amount,category,description,payment_method
2026-01-15,250.50,FOOD,Lunch,UPI
2026-01-16,1200,SHOPPING,Shoes,CARD
```
Dates are `YYYY-MM-DD`. Category accepts the key (`FOOD`) or label (`Food & Dining`); unknown ones become `OTHER`. Export first to see the exact format.

---

## ☁️ Deploy on PythonAnywhere (free)
1. Push to GitHub, then in a PythonAnywhere Bash console: `git clone <your-repo-url>`
2. `mkvirtualenv --python=python3.13 spendwise-venv` then `cd spendwise && pip install -r requirements.txt`
3. `python manage.py migrate && python manage.py collectstatic --noinput && python manage.py createsuperuser`
4. **Web tab** → Add a new web app → **Manual configuration** → matching Python version.
5. Set **Virtualenv**, **Source code** / **Working directory** to your project, and edit the **WSGI file** to set `DJANGO_SETTINGS_MODULE=spendwise.settings` plus env vars (`DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`).
6. **Static files:** URL `/static/` → Path `<project>/staticfiles`. Reload.

(Use **Render/Railway/PythonAnywhere** — not Vercel — since this is a Python backend.)

---

<p align="center"><i>Built by Nandini Gupta · know where your money actually goes.</i></p>
