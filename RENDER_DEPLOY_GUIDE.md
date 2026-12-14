# Deploying ICDS 2.0 to Render.com

This guide walks you through deploying the **ICDS 2.0 Integrated Platform** to [Render](https://render.com/) step-by-step.

---

## 🚀 Deployment Methods

You can deploy using either **Method A (Render Blueprint - Recommended)** or **Method B (Manual Web Service)**.

---

### Method A: Blueprint Deployment (Fastest & 1-Click)

The repository includes a `render.yaml` file that automatically provisions both the **Web Service** and a **PostgreSQL Database** for you.

1. **Push your code to GitHub:**
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   git push origin main
   ```
2. Go to your [Render Dashboard](https://dashboard.render.com/).
3. Click **New +** (top right) $\rightarrow$ **Blueprint**.
4. Connect your GitHub repository.
5. Render will automatically detect `render.yaml` and configure:
   - Web Service: `icds-2-0-platform`
   - Build Command: `./build.sh`
   - Start Command: `gunicorn config.wsgi:application`
   - PostgreSQL Database: `icds-postgres-db`
   - Generated secure `SECRET_KEY` and linked `DATABASE_URL`.
6. Click **Apply**.
7. Wait 2–3 minutes for the build and deployment to complete.
8. Your app will be live at `https://<your-service-name>.onrender.com`!

---

### Method B: Manual Web Service Setup

If you want to configure the services manually:

#### Step 1: Create a PostgreSQL Database (Optional but Recommended)
1. In Render Dashboard, click **New +** $\rightarrow$ **PostgreSQL**.
2. Name: `icds-db`
3. Plan: **Free**
4. Click **Create Database**.
5. Once created, copy the **Internal Database URL**.

#### Step 2: Create the Web Service
1. In Render Dashboard, click **New +** $\rightarrow$ **Web Service**.
2. Connect your GitHub repository.
3. Configure the settings:
   - **Name**: `icds-platform` (or your choice)
   - **Language**: `Python`
   - **Branch**: `main`
   - **Build Command**: `./build.sh`
   - **Start Command**: `python manage.py migrate && python manage.py seed_demo_data && gunicorn config.wsgi:application`
   - **Plan**: `Free`
4. Under **Environment Variables**, add:
   | Key | Value | Notes |
   | :--- | :--- | :--- |
   | `SECRET_KEY` | *(Click "Generate" or enter a long random string)* | Required |
   | `DEBUG` | `False` | Production safety |
   | `PYTHON_VERSION` | `3.12.0` | Python runtime |
   | `DATABASE_URL` | *(Paste Internal Database URL from Step 1)* | Connects Postgres |
   | `ALLOWED_HOSTS` | `.onrender.com,127.0.0.1,localhost` | Host header security |

5. Click **Deploy Web Service**.

---

## 👥 Seeding Demo Data on Render

Once your application is live, you can populate the database with sample beneficiaries, growth monitoring records, immunization tracks, and demo users:

1. In your Render Dashboard, go to your **Web Service** $\rightarrow$ Click the **Shell** tab on the left menu.
2. In the terminal shell, run:
   ```bash
   python manage.py seed_demo_data
   ```
3. Or create an administrative superuser:
   ```bash
   python manage.py createsuperuser
   ```

---

## 🔑 Default Seed Logins (After Seeding)
- **State Director / Admin**: `admin` / `password123`
- **CDPO Officer**: `cdpo_north` / `password123`
- **Supervisor**: `sup_sector1` / `password123`
- **Anganwadi Worker (AWW)**: `aww_centre1` / `password123`
- **Citizen Portal**: Accessible without login at `/`
