# Verification report

Development environment: Python 3.12, scikit-learn 1.8.0, Flask 3.1.2, Node.js 24, Chromium headless. Windows installation commands were prepared for Python 3.12 but not executed on Windows.

## Automated checks (passed)
- All five original model artifact SHA-256 hashes match the supplied ZIP.
- Independent evaluation of 1,389 finite sample vectors against the original serialized tree states matches the adapted sklearn models' predictions and probability vectors.
- Heart, liver and diabetes APIs use original models and store returned class; missing fields are rejected.
- Session authentication, password hashing, CSRF, role checks, user record isolation and PDF access controls tested.
- Registration/login, profile name update, password change, logout, admin account disable, hospital CRUD, feedback storage and review, educational chat, history view/delete and PDF generation tested in a disposable database.
- Vite production build passes; prebuilt frontend is included.

## Browser smoke checks (passed)
- Landing page, registration, user dashboard, heart, liver and diabetes assessment form submission and actual result display.
- Prediction history and chatbot.
- Mobile navigation and feedback submission at 390px viewport; no horizontal document overflow.
- Admin login and dashboard, user list, hospital create/edit/delete, feedback status update.
- No JavaScript page exceptions during the tested browser flows.
- Visual review of desktop landing, dashboard, prediction form, result, admin dashboard and mobile dashboard.

## Not tested/configuration-dependent
- Live SMTP delivery/password reset link delivery requires configured credentials; no external mail was sent.
- No real hospital records were supplied. Empty database is shipped; test fixtures are disposable and not included.
- No independent clinical validation or Windows-native run was performed.
- No public deployment or external penetration test was performed.
