# E-MATT Computer Training School Management Information System

Complete Python OOP + PyQt6 + PostgreSQL desktop management system built for **E-MATT Computer Training School** (*Empowering Digital Skills — Learn. Create. Innovate. Grow.*) using **Sierra Leone Leone (SLE)** currency and Administrator-controlled user provisioning.

## Tech Stack
- **Frontend:** Python 3.11+ & PyQt6 Desktop UI
- **Backend / OOP:** Encapsulation, Abstraction (`ABC`), Inheritance (`Person -> Student/Staff -> Instructor/Accountant`), Polymorphism
- **Database:** PostgreSQL 16+ (`psycopg2-binary` connection pool, 16 normalized 3NF tables, stored functions, stored procedures, triggers, views, indexes)

## Quick Setup Guide
1. **Create PostgreSQL Database:**
   ```bash
   createdb -U postgres ematt_school_db
   ```
2. **Run SQL Scripts in Order:**
   ```bash
   psql -U postgres -d ematt_school_db -f database/schema_3nf.sql
   psql -U postgres -d ematt_school_db -f database/advanced_features.sql
   psql -U postgres -d ematt_school_db -f database/seed_sample_data.sql
   ```
3. **Install Python Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Configure Environment:**
   Copy `.env.example` to `.env` and update `DB_PASSWORD` if needed.
5. **Run Unit Tests & Launch Application:**
   ```bash
   python -m unittest discover -s tests
   python main.py
   ```

## Seeded Demo Accounts (Password: `Admin@123`)
- `admin` — Administrator (Full Access)
- `registrar` — Registrar
- `instructor` — Instructor
- `accountant` — Accountant
- `student1` — Student
