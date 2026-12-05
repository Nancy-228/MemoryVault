# MemoryVault

A personal digital memory organizer built with Python, Streamlit and PostgreSQL.

## Features
- User registration and sign-in
- Password hashing with bcrypt
- Personal dashboard
- Create, view, edit and delete memories
- Memory categories and search
- Create, complete and delete reminders
- PostgreSQL database; no SQLite

## Requirements
- Python 3.10+
- PostgreSQL installed and running
- A PostgreSQL database named `memoryvault`

## Setup

### 1. Create the database
Open pgAdmin or `psql` and run:

```sql
CREATE DATABASE memoryvault;
```

### 2. Open this folder in VS Code

### 3. Create and activate a virtual environment

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:
```powershell
python -m venv .venv
.venv\Scripts\activate
```

### 4. Install packages
```bash
pip install -r requirements.txt
```

### 5. Configure PostgreSQL
Copy `.env.example` to a new file named `.env`.
Replace `YOUR_PASSWORD` with your PostgreSQL password. Keep `.env` private and never upload it to GitHub.

Example:
```env
DATABASE_URL=postgresql://postgres:your_actual_password@localhost:5432/memoryvault
```

If your PostgreSQL username, password, host or port is different, update the URL accordingly. URL-encode special characters in the password.

### 6. Run the app
```bash
streamlit run app.py
```

The app creates its tables automatically when it starts. Register an account to begin.

## Project structure
```text
MemoryVault/
├── app.py
├── database.py
├── schema.sql
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Security notes
- Passwords are stored as bcrypt hashes, not plain text.
- Database queries use parameters.
- Each memory and reminder query is scoped to the signed-in user.
- For a public deployment, add HTTPS, secure secret management, rate limiting and a production-grade session/authentication review.
