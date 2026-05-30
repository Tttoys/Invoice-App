# CPE494-erp-invoice-app-by-ai
ERP Invoice application generated and iteratively developed by a multi-agent AI coding team.

## Day 1 Setup (Windows PowerShell)

Run these commands from this repository root:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install django
```

Verify Django installation:

```powershell
python -c "import django; print(django.get_version())"
```
```mac
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```