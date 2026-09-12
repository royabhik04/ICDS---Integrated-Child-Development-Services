# ICDS 2.0 Local Setup & Installation Guide

Step-by-step instructions to configure, run, and develop the ICDS 2.0 Platform locally.

---

## 1. Prerequisites
- **Python**: Version 3.12, 3.13, or 3.14
- **Database**: MySQL 8.x (or built-in SQLite3)
- **Git**

---

## 2. Step-by-Step Installation

### Step 1: Clone Repository
```bash
git clone https://github.com/your-repo/ICDS_2.0.git
cd ICDS_2.0
```

### Step 2: Create Virtual Environment
```bash
# On Windows PowerShell:
python -m venv venv
.\venv\Scripts\Activate.ps1

# On macOS / Linux:
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Settings
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Inside `.env`, configure:
- `DB_ENGINE=mysql` (or `sqlite3` for zero-configuration local development)
- `DB_NAME=icds_internship`
- `DB_USER=root`
- `DB_PASSWORD=your_password`
- `DB_HOST=127.0.0.1`
- `DB_PORT=3306`

### Step 5: Execute Database Migrations
```bash
python manage.py migrate
```

### Step 6: Populate Realistic Fictional Seed Data
```bash
python manage.py seed_demo_data
```

### Step 7: Start Development Server
```bash
python manage.py runserver
```

Open your browser:
- **Citizen Portal**: `http://127.0.0.1:8000/`
- **Staff & Officer Login**: `http://127.0.0.1:8000/accounts/login/` (Username: `admin`, Password: `password123`)
- **Django Admin**: `http://127.0.0.1:8000/admin/`
- **REST APIs**: `http://127.0.0.1:8000/api/v1/`
- **GIS Map**: `http://127.0.0.1:8000/gis/centres/`

---

## 3. Running Automated Tests
```bash
python manage.py test
```
