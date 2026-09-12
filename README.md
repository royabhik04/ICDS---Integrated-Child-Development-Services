# ICDS 2.0: Integrated Monitoring, Nutrition & Awareness Platform

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.x%20%2F%206.x-green.svg)](https://www.djangoproject.com/)
[![Database](https://img.shields.io/badge/Database-MySQL%208%20%2F%20SQLite3-orange.svg)](https://www.mysql.com/)
[![REST API](https://img.shields.io/badge/API-DRF%20v1-red.svg)](https://www.django-rest-framework.org/)

The **ICDS Integrated Monitoring, Nutrition & Awareness Platform (ICDS 2.0)** is an enterprise-grade digital public health and administrative management system engineered for the Integrated Child Development Services (ICDS) ecosystem under the Ministry of Women & Child Development.

---

## 🌟 Key Platform Highlights

### 1. Dual-Portal Architecture
- **Citizen-Facing Nutrition & Awareness Portal**: Public food explorer with verified scientific nutritional compositions (ICMR-NIN IFCT standards), 2–3 food comparison matrix, interactive **Balanced Meal Builder**, age-specific feeding guides, low-cost regional recipes, myth-busting cards, and a **GIS-enabled Anganwadi Centre Locator** (Leaflet.js + OpenStreetMap).
- **Administrative & Operational Management Portal**: 7-tier role-based jurisdiction scoping across Super Admin, State Administrator, District Program Officer (DPO), Child Development Project Officer (CDPO), Sector Supervisor, Anganwadi Worker (AWW), and Anganwadi Helper (AWH).

### 2. Clinical Intelligence & Closed-Loop Action
- **Data-Driven WHO Child Growth Engine**: Box-Cox LMS transformation algorithm calculating precise Z-scores for Weight-for-Age (WFA), Height-for-Age (HFA), Weight-for-Height (WFH), and Mid-Upper Arm Circumference (MUAC).
- **Closed-Loop Anomaly Lifecycle**:
  $$\text{Anomaly Detected} \longrightarrow \text{Prioritized Risk Alert} \longrightarrow \text{Follow-up Assignment} \longrightarrow \text{Field Action Conducted} \longrightarrow \text{Supervisor Verification} \longrightarrow \text{Outcome Delta Evaluation} \longrightarrow \text{Case Resolution}$$
- **8-Dimension Centre Performance Index (CPI)**: Dynamic weighted ranking incorporating Attendance (20%), Nutrition Coverage (20%), Growth Monitoring (15%), Immunization (15%), Data Quality (10%), Stock Health (10%), Follow-up Completion (5%), and Clinical Outcome Improvement (5%).
- **Data Quality Subsystem**: Automated auditing for profile completeness, growth timeliness, coordinate accuracy, and duplicate anomalies.

---

## 🏗️ Technology Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.12+, Django 5.x / 6.x, Django REST Framework (DRF) |
| **Database** | MySQL 8.x (InnoDB, utf8mb4) / SQLite3 fallback |
| **Frontend** | HTML5, Vanilla CSS3 (Custom Design System), Bootstrap 5.3, JavaScript (ES6+), Chart.js 4.4, Leaflet.js, DataTables |
| **Document Engine** | ReportLab (Vector PDF Scorecards), OpenPyXL (Excel Master Registers), Pillow |
| **Security & Auth** | Custom User Model, PBKDF2 Hashing, CSRF Protection, Row-Level QuerySet Mixins, Audit Logging |

---

## 🚀 Quick Start Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-username/ICDS_2.0.git
cd ICDS_2.0

# Create and activate virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Environment Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Configure your database settings in `.env` (defaults to SQLite for instant local development).

### 3. Run Database Migrations
```bash
python manage.py migrate
```

### 4. Load Comprehensive Demo Data
Populate realistic demo records across all 20 apps (hierarchies, users, beneficiaries, growth records, inventory, recipes, food database):
```bash
python manage.py seed_demo_data
```

### 5. Run Development Server
```bash
python manage.py runserver
```
Visit the public platform at `http://127.0.0.1:8000/` and the staff portal login at `http://127.0.0.1:8000/accounts/login/`.

---

## 👥 Demo User Credentials

All demo users share the default development password: `password123`

| Username | Role | Administrative Jurisdiction |
|---|---|---|
| `admin` | Super Administrator | National / Central (All States) |
| `state_wb` | State Administrator | West Bengal State |
| `dpo_kolkata` | District Program Officer (DPO) | Kolkata District |
| `cdpo_urban1` | Child Development Project Officer (CDPO) | Kolkata Urban Project 1 |
| `supervisor_a` | Sector Supervisor | Park Circus Sector |
| `aww_parkcircus` | Anganwadi Worker (AWW) | Park Circus Model Centre #1 |

---

## 📊 Core Applications Overview (20 Decoupled Apps)

```
ICDS_2.0/
├── accounts/        # Custom User, 7 RBAC roles, jurisdiction mapping
├── locations/       # State, District, Block, Sector geographic hierarchy
├── centres/         # Anganwadi Centres, infrastructure checklist, GPS mapping
├── beneficiaries/   # Master roster, unique ID generator (ICDS-YYYY-ST-XXXXXX)
├── children/        # Birth metrics, delivery parameters, clinical profiles
├── maternal/        # Pregnancy records, automatic EDD calculator, ANC visits
├── health/          # Clinical checkups, illness episodes, hospital referrals
├── growth/          # WHO LMS reference data, Z-score computation engine
├── immunization/    # National Immunization Schedule (NIS), overdue vaccines
├── nutrition/       # Supplementary Nutrition (THR, HCM, Morning Snacks)
├── attendance/      # Daily beneficiary & staff attendance ledgers
├── inventory/       # Stock balances, double-entry transactions, reorder alerts
├── schemes/         # PMMVY, POSHAN Abhiyaan, SAG, cash assistance tracking
├── awareness/       # Verified food nutrient database, Meal Builder, Recipes, CMS
├── followups/       # Closed-loop case management, field action logs, sign-offs
├── outcomes/        # Clinical recovery metrics, weight deltas, outcome status
├── reports/         # PDF scorecard & Excel master export pipelines
├── notifications/   # Prioritized risk alerts, in-app notification badges
├── audit/           # Audit trail logging user actions, IP, JSON state diffs
├── dashboard/       # Role-specific analytics, Chart.js, dynamic CPI, Data Quality
├── services/        # Decoupled domain business logic engines
├── api/             # Django REST Framework versioned endpoints (/api/v1/)
└── templates/       # Semantic HTML5 UI templates & components
```

---

## 📄 License & Attribution
Developed for educational and public digital governance modernization under the Integrated Child Development Services (ICDS) framework.
Food nutritional attributes referenced from the *Indian Food Composition Tables (IFCT) - National Institute of Nutrition (ICMR-NIN)*.
