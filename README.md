# Healthora — Multiple Disease Prediction System

A lavender-themed, responsive educational assessment application for heart disease, liver disease and diabetes. React + Vite frontend, Flask API and SQLite database. The application uses the original trained Random Forest models supplied in the project ZIP. **No model was trained, replaced or rewritten.**

> For preliminary educational risk assessment only. Not a medical diagnosis, not a clinically validated medical device. Do not use it to diagnose, rule out or treat a condition.

## Quick start (Windows 11 / PowerShell)

Extract the ZIP and open the extracted **Healthora** folder in VS Code or PowerShell. Use Python **3.12** (64-bit recommended). Install Python from python.org if necessary, then check `py -3.12 --version`.

The frontend has already been built into `frontend/dist/`. **Node.js is not required to run the delivered project.**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open **http://127.0.0.1:5000/**. Keep the terminal running. Press Ctrl+C to stop the server.

1. Click Register and create your own user account (password at least 10 characters).
2. Sign in and choose a disease assessment.
3. Enter model-compatible measurements; use the example values below to demonstrate software behavior.
4. Run the assessment, view the actual class, download a PDF, and open Prediction history.

The app creates a local `instance/health.sqlite3` database and `instance/session.key` automatically. No database server is needed.

### Create an administrator

In a second PowerShell terminal, from the project folder:

```powershell
.\.venv\Scripts\python.exe -m flask --app app create-admin
```

Enter your administrator email, display name and password at the prompts. Use a different email from your user account. Visit **http://127.0.0.1:5000/admin-login** and sign in with those credentials. There are no hardcoded or default admin credentials.

### Linux / macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app app create-admin
python app.py
```

## Example inputs for demonstration

These are numeric model input fixtures, **not recommended values or a diagnosis**. Heart and liver examples are taken from the supplied example datasets. Diabetes is a synthetic software-test fixture.

| Heart (13) | Example |
|---|---:|
| Age | 63 |
| Recorded sex | Male (1) |
| Chest pain code | 3 |
| Resting blood pressure | 145 |
| Cholesterol | 233 |
| Fasting blood sugar > 120 | Yes (1) |
| Resting ECG code | 0 |
| Max heart rate | 150 |
| Exercise-induced angina | No (0) |
| ST depression | 2.3 |
| Peak ST slope code | 0 |
| Major vessels code | 0 |
| Thal test code | 1 |

| Liver (10) | Example |
|---|---:|
| Age | 65 |
| Recorded sex | Female (0) |
| Total bilirubin | 0.7 |
| Direct bilirubin | 0.1 |
| Alkaline phosphatase | 187 |
| ALT | 16 |
| AST | 18 |
| Total proteins | 6.8 |
| Albumin | 3.3 |
| Albumin/globulin ratio | 0.9 |

| Diabetes (8) | Example |
|---|---:|
| Pregnancies | 2 |
| Glucose | 120 |
| Diastolic blood pressure | 70 |
| Skin thickness | 25 |
| Insulin | 80 |
| BMI | 28 |
| Diabetes pedigree function | 0.4 |
| Age | 45 |

The server preserves the exact original feature order even though the UI groups fields differently. Input ranges are broad technical guardrails, not clinical reference ranges. Heart categorical values are constrained to codes observed in the provided dataset; their full clinical codebook was not supplied. Do not guess missing measurements.

## User and admin features

- Responsive public landing page and registration/login with password visibility.
- Protected user dashboard, real record counts and disease activity chart.
- Three model-backed assessment forms with numeric/categorical validation.
- Actual binary class display with correct disease-specific label interpretation, timestamp, input summary and downloadable PDF.
- User-isolated history with search, disease filter, date sorting, pagination, view and delete.
- Profile editing, password change and logout.
- Hospital directory with search by location/specialty and source website.
- Educational, rule-based chatbot (no API key needed). It explains the app and refuses medical diagnosis/medication advice.
- Feedback with rating and comments.
- Role-protected admin dashboard, account enable/disable, hospital CRUD, feedback status management.
- Forgot/reset password workflow; email delivery needs SMTP configuration (see below).

**Hospitals:** the source project did not contain a hospital database; the delivered database starts empty. Admins can enter real listings after checking their official source. The app requires a source URL but does not automatically audit its contents. Do not add fabricated data for demonstration.

## Model integration and compatibility

All five supplied binary pickle files are preserved byte-for-byte. The source application loaded them with pickle and passed ordered numeric arrays directly to `.predict()`. No external scaler or encoder files were supplied.

| Model | Actual estimator | Trees | Features | Stored scikit-learn version |
|---|---|---:|---:|---|
| heart.pkl | RandomForestClassifier | 100 | 13 | 0.22.2.post1 |
| liver.pkl | RandomForestClassifier | 20 | 10 | 0.22.2.post1 |
| diabetes.pkl | RandomForestClassifier | 20 | 8 | 0.24.1 |
| kidney.pkl | RandomForestClassifier | 20 | 18 | 0.23.1 |
| cancer.pkl | RandomForestClassifier | 20 | 26 | 0.22.2.post1 |

Kidney and cancer artifacts and original code remain archived in the project; the modern assessment UI implements the three requested diseases only.

The old sklearn tree format is incompatible with sklearn 1.8 without adaptation. `model_service.py` reconstructs the original tree nodes in memory using the current node dtype, copies all original learned node fields, normalizes legacy class counts to the equivalent proportions, and supplies required estimator metadata. Missing-value support is not introduced: nonfinite inputs are rejected. The code calls the original loaded classifier's `.predict()` method; it never calls `.fit()`. Only trusted bundled artifacts should be loaded.

Tests independently parse original serialized raw tree states, traverse their original learned splits, average leaf distributions and compare with adapted sklearn class probabilities and predictions. They verify all five SHA-256 hashes and compare 1,389 rows (500 generated finite vectors, 3 sample fixtures, and 886 source dataset rows). This is a compatibility/equivalence test, **not a clinical accuracy evaluation**.

### Class mapping

- Heart: class 1 is the disease-associated target in the supplied heart dataset.
- Liver: the training notebook explicitly changes the source labels 1 → 0 and 2 → 1. Thus class **0** is disease-associated and class **1** is not. The legacy result page interpreted class 1 generically, which was incorrect for liver. The new mapping follows the notebook and dataset.
- Diabetes: class 1 is disease-associated under the documented Outcome mapping and original application. The diabetes training CSV is absent and the visible script writes a different filename, so independent confirmation of the precise model training provenance is not possible.

The application displays binary class interpretation only. It does not display percentages, fake confidence values, or claim diagnostic accuracy. The original notebook accuracy statements are not independent clinical validation.

## Optional configuration

Use environment variables before running the application. Example PowerShell (replace values with yours):

```powershell
$env:PORT="5000"
$env:SECRET_KEY="replace-with-a-long-random-secret"
$env:APP_PUBLIC_URL="https://your-real-host.example"
$env:SMTP_HOST="smtp.your-provider.example"
$env:SMTP_PORT="587"
$env:SMTP_FROM="your-sender@example.com"
$env:SMTP_USER="your-smtp-user"
$env:SMTP_PASSWORD="your-smtp-password"
```

SMTP uses STARTTLS. Without SMTP configuration, forgot password displays a truthful configuration-required message instead of claiming an email was sent. Reset tokens are hashed, single-use and expire in 30 minutes. No external email was sent during development.

For a real HTTPS deployment set COOKIE_SECURE=1, a strong SECRET_KEY, correct APP_PUBLIC_URL, and a persistent APP_DATA_DIR. Never expose Flask's development server publicly. On Linux use Gunicorn:
```bash
gunicorn --workers 2 --bind 127.0.0.1:5000 app:app
```
A reverse proxy must provide HTTPS. Before handling real patient data, obtain an appropriate privacy/security review, encrypted storage/backups, maintainable access controls, audit logging, consent/retention policies, and clinical validation. The local SQLite project is intended for demonstration.

## Frontend development

Node.js 22+ and npm recommended. From the project folder:
```powershell
cd frontend
npm ci
npm run dev
```
Run the Flask server on port 5000 in another terminal. The Vite development server proxies /api to Flask; open the URL printed by Vite. To build for the Flask server:
```powershell
npm run build
```
React source is in frontend/src. The UI uses Lucide React icons, Recharts, Framer Motion, and a custom responsive CSS design system rather than an additional Tailwind build dependency. The hero photograph is generated for this interface. Legacy assets remain in the archive and are not used by the new UI.

## Tests

From the project directory after installing requirements:
```powershell
.\.venv\Scripts\python.exe tests\test_system.py
```
Tests run in disposable isolated databases, not the actual app database. Coverage includes original model hashes, modern compatibility against raw stored trees, three prediction paths, validation, registration/login, CSRF, user isolation, PDF generation, history deletion, feedback, chatbot, admin authorization, hospital CRUD, account deactivation, profile and password changes, and logout.

## Folder structure

```
Healthora/
  app.py                  Flask API, authentication, local database, SPA serving
  model_service.py        Original artifact loader and compatibility bridge
  schemas.py              Exact feature schema and validation
  models/                 Original five untouched pickle files
  Dataset/                Source datasets
  Notebooks/             Original ML analysis/training materials (not rerun)
  frontend/
    src/                  React views, API client, design system
    public/               Original generated hero image
    dist/                 Built frontend (ready to run)
    package.json
    package-lock.json
  legacy/                 Original backend code, templates, frontend, requirements
  tests/                  Automated integration and equivalence checks
  requirements.txt
  README.md
```

## API overview

All mutating requests require the session CSRF header obtained from GET /api/session. Authenticated endpoints also require the same-origin session cookie. User registration cannot create an admin.

- GET /api/session, GET /api/models
- POST /api/auth/register, login, logout, forgot, reset
- POST /api/predict/{heart|liver|diabetes}
- GET /api/predictions, GET/DELETE /api/predictions/{id}, GET /api/predictions/{id}/report
- GET /api/hospitals, POST /api/feedback, POST /api/chat
- PATCH /api/profile, POST /api/profile/password
- GET /api/admin/dashboard, GET /api/admin/users, PATCH /api/admin/users/{id}
- POST /api/admin/hospitals, PUT/DELETE /api/admin/hospitals/{id}
- GET /api/admin/feedback, PATCH /api/admin/feedback/{id}

## Troubleshooting

- **Model unavailable:** ensure models/ contains the original files and the pinned Python packages are installed. Do not replace artifacts or use an arbitrary sklearn version. Run the equivalence tests.
- **No hospitals:** sign in as admin and enter verified listings from official hospital sources.
- **Port in use:** set PORT to another local port before running app.py. If using Vite dev mode, update its proxy port as well.
- **Forgot password not sending:** configure SMTP and the public URL, or use the administrator-assisted account procedure outside this demo.
- **Database:** back up instance/ before any reset. Deleting instance/ erases accounts, saved assessments, hospital records, feedback and sessions.
