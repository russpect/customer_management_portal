# Cabot Financial - Customer Management Portal

A Flask and SQLite web application for looking up and updating customer account details.

The portal is built around a call-centre workflow: an agent signs in, enters a customer's account reference number into the search bar, and views or updates their contact details. Both standard agents and admins can manage customer contact information, while user management is restricted to admins.

**Live instance (Azure):** https://customermanagementportal-gdczd4a6dye5hqgd.ukwest-01.azurewebsites.net/ *(hosted on the free F1 tier, so the first request after inactivity may take ~15 seconds to wake up).*

## Features

- **Authentication & RBAC:** All routes require sign-in via `/login`.
  - **Standard (`jbloggs`):** Look up accounts by reference number and update customer names, phone numbers, email addresses, and postal addresses.
  - **Admin (`admin`):** Standard permissions plus user access management (create/edit users, reset passwords, and enable/disable accounts).
- **Search-only home screen:** Customer lists are never shown on the home page; accounts are only loaded by exact numeric reference (`10001`–`10008`).
- **Multi-account tabs:** Opening multiple accounts adds tabs along the top so agents can switch between them or close them independently.
- **Read-only financial fields:** Agents cannot create new accounts or edit account balances/creditors.
- **Confirmation dialogs:** Add, edit, and delete actions prompt for confirmation before saving.

## Logins

| Username | Password | Role |
| :--- | :--- | :--- |
| `admin` | `testadmin123!` | `admin` |
| `jbloggs` | `testuser123!` | `standard` |

Sample customer accounts (`10001` to `10008`, e.g. `10001` for James Holloway) are also seeded into `cabot_financial.db` on first run.

## Architecture & Project Structure

The codebase separates data access, business/routing logic, and presentation:

- `app.py` — Application factory (`create_app`), Blueprint registration, navigation context processor, and error handlers (`403`, `404`).
- `models.py` — SQLAlchemy ORM models (`Role`, `User`, `Customer`, `Account`, `Address`, `PhoneNumber`, `EmailAddress`) with foreign-key enforcement.
- `repository.py` — Data access layer (`RoleRepository`, `UserRepository`, `AccountRepository`) encapsulating SQLAlchemy queries.
- `controllers/` — Flask Blueprints and auth decorators:
  - `auth_controller.py` (`/login`, `/logout`)
  - `account_controller.py` (`/`, `/search`, `/account/<ref>`, and contact CRUD)
  - `user_controller.py` (`/users` admin routes)
  - `decorators.py` (`login_required`, `admin_required`)
- `view_models/` — Dataclass ViewModels (`NavbarViewModel`, `AccountDetailViewModel`, `UserManagementViewModel`) that shape data for Jinja2 templates.
- `templates/` & `static/` — Jinja2 HTML templates, CSS, and JavaScript.
- `seed_data.py` — Populates initial roles, staff users, and sample accounts.
- `config.py` — Flask and SQLite configuration.
- `run.py` — Development server entry point.
- `test_app.py` — `unittest` suite covering auth, RBAC, search, tabs, CRUD, and ViewModels.

## Running Locally

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

2. Start the server:
   ```powershell
   python run.py
   ```
   (On Windows you can also use `run.bat` or `run.ps1`.)

3. Open `http://127.0.0.1:5000`, sign in with one of the logins above, and search for an account reference such as `10001`.

## Running Tests

```powershell
python -m unittest test_app.py -v
```

## Azure Hosting

The app is deployed to **Azure App Service (Linux, Free F1)** via GitHub Actions on pushes to `main`:

- **Startup command:** `gunicorn --bind=0.0.0.0 --timeout 600 run:app`
- **App settings:** `SECRET_KEY`, `SCM_DO_BUILD_DURING_DEPLOYMENT=1`, and `DATABASE_URL=sqlite:////home/cabot_financial.db` (so the SQLite file persists in `/home` across restarts).
