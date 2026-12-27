# Student Placement and Recruitment Management System
Python 3 + Django + MySQL + Bootstrap 5

Three roles: **Student**, **Company**, **Admin / Placement Officer**.

---
## 1. Folder structure
```
sprms/
├── manage.py                  run commands (runserver, migrate, test)
├── requirements.txt           Python packages
├── database_setup.sql         creates the MySQL database
├── placement_system/          project settings and main urls
├── accounts/                  custom User (role), login, register, role decorators
├── students/                  StudentProfile + student pages
├── companies/                 Company, Job, CompanyVisit + company pages
├── placement/                 Application, Interview, Notification, PlacementRecord,
│                              admin pages, eligibility logic, tests, seed_demo command
├── templates/                 all HTML pages (Bootstrap 5)
├── static/css/style.css
├── media/                     uploaded resumes, photos (created automatically)
└── docs/UML_Diagrams.md       10 Mermaid diagrams
```

## 2. Install software (Windows)
1. **Python 3.10+** from python.org (tick "Add Python to PATH").
2. **VS Code** + the "Python" extension.
3. **XAMPP** (for MySQL). Open XAMPP Control Panel and **Start MySQL**.

## 3. Set up the project (VS Code terminal)
Open the `sprms` folder in VS Code, then Terminal → New Terminal:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
If `pip install mysqlclient` fails on Windows, run `pip install pymysql` instead. The project already
switches to PyMySQL automatically (see `placement_system/__init__.py`).

## 4. Create the MySQL database
Open http://localhost/phpmyadmin → **SQL** tab → paste the content of `database_setup.sql` → Go.
Or in the terminal: `mysql -u root -e "CREATE DATABASE placement_db CHARACTER SET utf8mb4;"`

If your MySQL user or password is different, edit `DATABASES` in `placement_system/settings.py`
(XAMPP default: user `root`, empty password).

## 5. Create tables and demo data
```
python manage.py makemigrations accounts students companies placement
python manage.py migrate
python manage.py seed_demo
```
`seed_demo` creates these logins:

| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@12345 |
| Company | techcorp | Company@12345 |
| Student | student1 | Student@12345 |

## 6. Run
```
python manage.py runserver
```
Open http://127.0.0.1:8000/ . Stop the server with Ctrl + C.

No MySQL yet? Quick test with SQLite: `set USE_SQLITE=1` (Windows cmd) before the commands above.

## 6b. Company login
Company login page: http://127.0.0.1:8000/company/login/ (e-mail or username + password).
Forgot password: the reset e-mail is printed in the VS Code terminal (console e-mail backend).
Change password: "Change Password" in the top menu (all roles).

## 7. Try the complete workflow (manual test)
1. Open **Register as Student**, fill the form → "wait for approval" message.
2. Try to log in → you see "waiting for admin approval".
3. Log in as `admin` → **Approvals** → Approve the student.
4. Log in as the student → **Profile → Edit**: fill details, upload a PDF resume, percentage, skills.
5. As `admin` (or `techcorp`) → **Add Job** (domain and passout year must match the student) → eligible students are notified.
6. Student: bell icon shows the notification → **Jobs** → **Details** → **Apply Now**.
7. Admin → **Applications** → **Update** to *Under Process*; company → **Applications** → *Shortlisted*.
8. Admin → **Schedule Interview** (date, time, location). Student sees it under **Interviews**.
9. Company or admin sets **Selected** (or **Rejected**).
10. Student **History** shows the placement; Admin **Dashboard** and **Reports** show the numbers.

## 8. Automated tests
```
python manage.py test
```
Expected: `Ran 24 tests ... OK`. Tests cover registration and approval, role-based access, profile file
validation, eligibility filtering, applying and opting out, job posting notifications, interview
scheduling, Selected and Rejected status.

## 9. Admin operations (Phase 7)
| Task | Where |
|---|---|
| Approve / reject students and companies | Approvals |
| Register or edit students; filter by domain, year, status | Students |
| Add or manage companies (with or without login) | Companies |
| Post jobs; filter by domain, location, package; see eligible students; notify | Jobs |
| Check applications, update status, add notes | Applications |
| Schedule or edit interviews | Applications → Schedule Interview; More → Interviews |
| Company visits (with photos), hiring history | More menu |
| Send notifications | More → Send Notification |
| Placement report and CSV download | More → Reports |
| Raw database admin screens | http://127.0.0.1:8000/django-admin/ |

## 10. Security features
Hashed passwords, CSRF protection on all forms, role decorators on every view, admin approval before login,
PDF-only resumes (max 2 MB, checked by extension and "%PDF" header), JPG/PNG-only photos, form validation
for phone, percentage, URLs, dates, and POST-only actions for delete, approve and logout.

## 11. Final submission checklist
- [ ] Project runs with `python manage.py runserver` and `python manage.py test` passes
- [ ] Export database: phpMyAdmin → `placement_db` → Export → save as `placement_db.sql`
- [ ] Screenshots of every page, roles and dashboard
- [ ] Diagrams from `docs/UML_Diagrams.md` rendered as images
- [ ] Delete the `venv` folder and `__pycache__` before zipping; keep `requirements.txt`
- [ ] Include this README as the "how to run" document
- [ ] Before real deployment: change `SECRET_KEY`, set `DEBUG = False`, set `ALLOWED_HOSTS`

## 12. Common errors
| Error | Fix |
|---|---|
| `No module named MySQLdb` | `pip install mysqlclient` or `pip install pymysql` |
| `Can't connect to MySQL server` | Start MySQL in XAMPP; check settings.py |
| `Unknown database 'placement_db'` | Run step 4 |
| `Table ... doesn't exist` | Run `makemigrations` then `migrate` |
| `ImageField needs Pillow` | `pip install Pillow` |
| Uploaded files do not open | Keep `DEBUG = True` locally (media served by Django) |
