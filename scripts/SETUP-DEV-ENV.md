# ProTools Local Development Environment Setup - macOS

**Target Platform:** macOS (Intel or Apple Silicon)
**Project:** ProTools
**Last Updated:** October 31, 2025

---

## Quick Start (Bare Minimum)

If you just want to get ProTools running ASAP:

```bash
# 1. Install PostgreSQL
brew install postgresql@15
brew services start postgresql@15

# 2. Create database (owned by you)
psql postgres -c "CREATE DATABASE protools;"

# Find your username
USER=$(whoami)

# 4. Set up Python
pyenv local 3.12.4
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

# 6. Run ProTools
python manage.py runserver
```

**Common Issues:**
- If you get "role postgres is not allowed to login", see [troubleshooting](#issue-role-postgres-is-not-allowed-to-login-or-role-postgres-cannot-login)
- If you get "must be owner of database protools", see [troubleshooting](#issue-programmingerror-must-be-owner-of-database-protools)
- If you get "role protools_admin does not exist", see [troubleshooting](#issue-role-protools_admin-does-not-exist-or-unable-to-create-django_migrations-table)

---

## Table of Contents

1. [Quick Start](#quick-start-bare-minimum)
2. [Prerequisites](#prerequisites)
3. [Install PostgreSQL](#install-postgresql)
4. [Configure PostgreSQL](#configure-postgresql)
5. [Set Up Python Environment](#set-up-python-environment)
6. [Install Python Dependencies](#install-python-dependencies)
7. [Configure protools Settings](#configure-protools-settings)
8. [Initialize Database](#initialize-database)
9. [Run protools Locally](#run-protools-locally)
10. [Verify Installation](#verify-installation)
11. [Troubleshooting](#troubleshooting)
12. [Next Steps](#next-steps)

---

## Prerequisites

### System Requirements

- **macOS:** 11.0 (Big Sur) or later
- **Memory:** 8GB RAM minimum (16GB recommended)
- **Disk Space:** 5GB free space
- **Network:** Internet connection for downloading dependencies

### Required Tools

You'll need to install these tools if you don't have them:

- **Homebrew** - Package manager for macOS
- **Python 3.11** - Programming language
- **PostgreSQL 15** - Database server
- **Git** - Version control (usually pre-installed)

---

## Install PostgreSQL

### Option 1: Install via Homebrew (Recommended)

**1. Install Homebrew (if not already installed):**
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

**2. Install PostgreSQL:**
```bash
brew install postgresql@15
```

**3. Add PostgreSQL to PATH:**

For **Intel Macs:**
```bash
echo 'export PATH="/usr/local/opt/postgresql@15/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

For **Apple Silicon (M1/M2/M3):**
```bash
echo 'export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

**4. Start PostgreSQL service:**
```bash
brew services start postgresql@15
```

**5. Verify installation:**
```bash
psql --version
# Should output: psql (PostgreSQL) 15.x
```

### Option 2: Install Postgres.app (Alternative)

**1. Download Postgres.app:**
- Visit https://postgresapp.com/
- Download and install the app
- Open Postgres.app and initialize a new server

**2. Add to PATH:**
```bash
echo 'export PATH="/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc
```

---

## Configure PostgreSQL

### Understanding protools's Database Configuration

protools's `settings_overrides.py` contains:
```python
DATABASES["admin"] = {**admin_db, "PASSWORD": "password"}
```

This configuration attempts to connect as the `postgres` user. However, **on macOS with Homebrew PostgreSQL**, the `postgres` role often doesn't have LOGIN privileges.

### Recommended Setup for macOS

**The easiest approach is to use your macOS username** (which Homebrew PostgreSQL creates as a superuser):

**1. Find your username:**
```bash
whoami
# Output: yourname
```

**2. Create the database (owned by you):**
```bash
# Creating the database this way makes YOU the owner
psql postgres -c "CREATE DATABASE protools;"

# Verify you own it
psql postgres -c "SELECT datname, pg_catalog.pg_get_userbyid(datdba) AS owner FROM pg_database WHERE datname='protools';"
# Should show: protools | yourname
```

**3. Update `protools/protools/settings_overrides.py`:**
```python
from protools.settings import DATABASES, admin_db

# Use your macOS username (no password needed)
DATABASES["admin"] = {
    **admin_db,
    "USER": "yourname",  # Replace with output from whoami
    "PASSWORD": None
}

# Disable complex permission management for local dev
# (avoids "role protools_admin does not exist" errors)
TABLE_OWNER = None
TABLE_PERMISSIONS = []

# Rest of the file stays the same
DEFAULT_ENABLEMENTS = {
    "android": [101, 102, 103, 104],
    "iOS": [],
}

protools_CODE_SIGN_KEY = """-----BEGIN PRIVATE KEY-----
...
-----END PRIVATE KEY-----"""
```

**4. Verify connection:**
```bash
psql postgres -d protools -c "SELECT version();"
# Should connect without errors
```

That's it! You now have the minimum required PostgreSQL setup.

### Alternative: Use postgres User (Keep settings_overrides.py Unchanged)

If you prefer to keep `settings_overrides.py` unchanged and use the `postgres` user with the `protools_app` permissions system:

**1. Set up PostgreSQL roles and database:**
```bash
psql postgres << 'EOF'
CREATE USER protools_app WITH PASSWORD 'password' SUPERUSER;
CREATE ROLE protools_admin; CREATE ROLE protools_writer; CREATE ROLE protools_reader;
GRANT protools_admin TO protools_app;
CREATE DATABASE protools;
EOF
```

This creates:
- `protools_app` user with superuser privileges (for migrations)
- Three roles for the permission system (`protools_admin`, `protools_writer`, `protools_reader`)
- Grants `protools_admin` to `protools_app` (so it can set table ownership)
- Creates the `protools` database

**2. Verify setup:**
```bash
# Check users and roles exist
psql postgres -c "\du"
# Should show: protools_app (Superuser), protools_admin, protools_writer, protools_reader

# Check database exists
psql postgres -c "\l protools"
# Should show: protools database

# Test connection as protools_app
psql -U protools_app -d protools -c "SELECT current_user, current_database();"
# Enter password: password
# Should output: protools_app | protools
```

**3. Keep `settings_overrides.py` as-is** (it already uses `protools_app`/`password`)

**4. Run protools:**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools
source venv/bin/activate
python manage.py setup_and_runserver
```

### Optional: Additional Users and Roles (Production-like Setup)

For a production-like environment with proper role separation, you can create additional users:

```bash
psql postgres
```

```sql
-- Create roles
CREATE ROLE protools_writer;
CREATE ROLE protools_reader;

-- Create application user
CREATE USER protools_app WITH PASSWORD 'protools_app';

-- Grant permissions
GRANT protools_writer TO protools_app;

-- Grant privileges on database
GRANT ALL PRIVILEGES ON DATABASE protools TO protools_app;

\q
```

Then update `settings_overrides.py` to use this user:
```python
DATABASES["default"] = {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "protools",
    "USER": "protools_app",
    "PASSWORD": "protools_app",
    "HOST": "localhost",
    "PORT": "5432",
}
```

### Troubleshooting Password Authentication

If you prefer **no password** for local development:

**Option 1: Allow local connections without password**

Edit PostgreSQL's `pg_hba.conf`:
```bash
# Find pg_hba.conf location
psql postgres -c "SHOW hba_file;"

# Edit the file (use the path from above)
# On Intel Mac: /usr/local/var/postgresql@15/pg_hba.conf
# On Apple Silicon: /opt/homebrew/var/postgresql@15/pg_hba.conf
```

Change this line:
```
local   all             all                                     peer
```

To:
```
local   all             all                                     trust
```

Restart PostgreSQL:
```bash
brew services restart postgresql@15
```

**Option 2: Use environment variable**

Instead of hard-coding password in settings_overrides.py:
```bash
export ADMIN_DB_PASSWORD="your_password"
```

Then remove the PASSWORD override from `settings_overrides.py`:
```python
# Just use admin_db as-is, which reads from environment
DATABASES["admin"] = admin_db
```

---

## Set Up Python Environment

### Install Python 3.11

**Using Homebrew:**
```bash
brew install python@3.11
```

**Verify installation:**
```bash
python3.11 --version
# Should output: Python 3.11.x
```

### Create Virtual Environment

**1. Navigate to the protools project directory:**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools
```

**2. Create virtual environment:**
```bash
python3.11 -m venv venv
```

**3. Activate virtual environment:**
```bash
source venv/bin/activate
```

You should see `(venv)` prefix in your terminal prompt.

**Note:** You'll need to run `source venv/bin/activate` every time you open a new terminal window to work on protools.

---

### Install Dependencies

**1. Install requirements:**
```bash
pip install -r requirements.txt
```

**2. Install development requirements (optional but recommended):**
```bash
pip install -r dev_requirements.txt
```

**3. Verify installation:**
```bash
pip list | grep -E "Django|psycopg2|dw-"
```

You should see:
- Django 5.0.x
- psycopg2-binary 2.9.x
- dw-django-permissioned-db
- dw-graypy
- dw-utility-observability-pywheel

---

## Configure protools Settings

### Create settings_overrides.py

protools uses `settings_overrides.py` to override default settings for local development.

**1. Create the file (if it doesn't exist):**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools/protools
```

**2. Edit `settings_overrides.py`:**

The file should already exist with content similar to:

```python
from protools.settings import DATABASES, admin_db

# Database configuration
DATABASES["admin"] = {**admin_db, "PASSWORD": "password"}

# Which code files to deliver to clients
DEFAULT_ENABLEMENTS = {
    "android": [101, 102, 103, 104],
    "iOS": [],
}

# RSA private key for signing code files
protools_CODE_SIGN_KEY = """-----BEGIN PRIVATE KEY-----
... (your key here) ...
-----END PRIVATE KEY-----"""
```

**3. Key Configuration Options:**

You can add these additional settings if needed:

```python
# Enable debug logging
DEBUG = True

# Database connection (if different from default)
DATABASES["default"] = {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "protools",
    "USER": "protools_app",
    "PASSWORD": "protools_app",
    "HOST": "localhost",
    "PORT": "5432",
}

# Disable external services for local dev
LAPI_URL = None  # Skip analytics logging

# Logging level
LOG_LEVEL = "DEBUG"
```

### Alternative: Use Environment Variables

Instead of modifying `settings_overrides.py`, you can use environment variables:

```bash
# Add to ~/.zshrc
export ADMIN_DB_PASSWORD="password"
export DB_HOST="localhost"
export ADMIN_DB_USER="postgres"

# Reload shell
source ~/.zshrc
```

---

## Initialize Database

protools uses `dw-django-permissioned-db` which provides a convenient setup command.

### Run Setup and Migrations

**1. Navigate to project root:**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools
```

**2. Make sure virtual environment is active:**
```bash
source venv/bin/activate
```

**3. Run the all-in-one setup command:**
```bash
python manage.py setup_and_runserver
```

This command will:
- ✅ Wipe the local database (safe for development)
- ✅ Run all migrations
- ✅ Create database tables with proper permissions
- ✅ Generate sample data
- ✅ Start the Django development server

**If you see an error**, proceed with manual steps below.

### Manual Database Setup (Alternative)

If `setup_and_runserver` fails, do these steps manually:

**1. Initialize the database:**
```bash
python manage.py init_db
# Type "yes" when prompted to nuke existing database
```

**2. Run migrations:**
```bash
python manage.py migrate --database admin
```

**3. Create sample data (optional but recommended):**
```bash
python manage.py create_sample_data
```

This creates:
- Sample partner keys
- Sample code files
- Test data for development

**4. Create a Django admin user (optional):**
```bash
python manage.py create_user
# Follow prompts to create username and password
```

---

## Run protools Locally

### Start the Development Server

**1. Activate virtual environment (if not already active):**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools
source venv/bin/activate
```

**2. Start the server:**
```bash
python manage.py runserver
```

**3. You should see:**
```
Watching for file changes with StatReloader
Performing system checks...

System check identified no issues (0 silenced).
October 31, 2025 - 12:00:00
Django version 5.0.7, using settings 'protools.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CONTROL-C.
```

**4. The server is now running at:**
- **Base URL:** http://localhost:8000
- **Status endpoint:** http://localhost:8000/status/
- **Bootstrap endpoint:** http://localhost:8000/bootstrap/
- **API docs:** http://localhost:8000/docs/

### Run with DAPR (Optional - for Production-like Environment)

If you want to test with DAPR sidecar (monitoring, tracing):

**1. Install DAPR CLI:**
```bash
brew install dapr/tap/dapr-cli
```

**2. Initialize DAPR:**
```bash
dapr init
```

**3. Create DAPR secrets file:**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools
echo '{}' > protools-secrets.json
```

**4. Run with DAPR:**
```bash
DW_LOGGING_LOKI_WRITE_BASE_URI="http://localhost:3100/loki" \
DW_TRACING_OTEL_ENDPOINT_ADDRESS_GRPC="http://localhost:4317" \
DW_TRACING_SERVICE_NAME="protools" \
dapr run --app-id protools --app-port 8000 --dapr-http-port 3501 \
  --config ./development/dapr/protoolsappconfig.yaml \
  --resources-path ./development/dapr/components \
  -- python manage.py runserver 0.0.0.0:8000
```

---

## Verify Installation

### Test 1: Status Endpoint

**Open browser or use curl:**
```bash
curl http://localhost:8000/status/
```

**Expected response:**
```json
{
  "name": "protools",
  "build_date": null,
  "commit": "None",
  "version": "Development",
  "status": "pass",
  "time": "2025-10-31T12:00:00.000000Z",
  "checks": [
    {
      "name": "DB connection",
      "status": "pass",
      "description": "Make sure the app can open a connection to the database",
      "outcome": "Able to connect to the db"
    },
    {
      "name": "LAPI connection",
      "status": "warn",
      "description": "Check if a LAPI url is set",
      "outcome": "LAPI url is not configured"
    }
  ],
  "server_name": "your-mac-hostname"
}
```

✅ **Success indicators:**
- `"status": "pass"` - Overall status is good
- DB connection check is "pass" - Database is working
- LAPI warning is OK for local development

### Test 3: Run Unit Tests

**Run all tests:**
```bash
python manage.py test
```

**Expected output:**
```
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
..........
----------------------------------------------------------------------
Ran X tests in Y.XXXs

OK
Destroying test database for alias 'default'...
```

---

## Troubleshooting

### Issue: "psql: command not found"

**Cause:** PostgreSQL bin directory not in PATH

**Solution:**
```bash
# For Homebrew Intel Mac
export PATH="/usr/local/opt/postgresql@15/bin:$PATH"

# For Homebrew Apple Silicon
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"

# For Postgres.app
export PATH="/Applications/Postgres.app/Contents/Versions/latest/bin:$PATH"

# Add to ~/.zshrc to make permanent
```

---

### Issue: "role postgres is not allowed to login" or "role postgres cannot login"

**Cause:** The `postgres` role exists but doesn't have LOGIN privilege (common on Homebrew PostgreSQL)

**Solution 1 - Use your macOS username (Recommended):**

Find your username:
```bash
whoami
# Output: yourname
```

Check PostgreSQL users:
```bash
psql postgres -c "\du"
# Look for your username with Superuser privileges
```

Update `protools/protools/settings_overrides.py`:
```python
from protools.settings import DATABASES, admin_db

DATABASES["admin"] = {
    **admin_db,
    "USER": "yourname",  # Replace with your actual macOS username
    "PASSWORD": None      # No password needed for local superuser
}

# Keep the rest of the file as-is...
```

**Solution 2 - Grant LOGIN to postgres role:**
```bash
# Connect to PostgreSQL
psql postgres

# Grant LOGIN privilege
ALTER ROLE postgres WITH LOGIN PASSWORD 'password';

\q
```

**Solution 3 - Create new superuser:**
```bash
psql postgres -c "CREATE ROLE protools_admin WITH LOGIN SUPERUSER PASSWORD 'password';"
```

Then update `settings_overrides.py`:
```python
DATABASES["admin"] = {**admin_db, "USER": "protools_admin", "PASSWORD": "password"}
```

---

### Issue: "psql: FATAL: role 'your-username' does not exist"

**Cause:** PostgreSQL is trying to connect with your macOS username

**Solution:**
```bash
# Connect as postgres user explicitly
psql -U postgres -d protools
```

---

### Issue: "ProgrammingError: must be owner of database protools"

**Cause:** The database exists but is owned by a different user than the one you're connecting with

**Solution 1 - Change database ownership (Recommended):**
```bash
# Find your username
whoami
# Output: yourname

# Change database owner to your user
psql postgres -c "ALTER DATABASE protools OWNER TO yourname;"

# Verify
psql postgres -c "SELECT datname, pg_catalog.pg_get_userbyid(datdba) AS owner FROM pg_database WHERE datname='protools';"

# Try again
python manage.py setup_and_runserver
```

**Solution 2 - Make your user a superuser:**
```bash
whoami
# Output: yourname

psql postgres -c "ALTER USER yourname WITH SUPERUSER;"
```

**Solution 3 - Drop and recreate database:**
```bash
# Drop existing database
psql postgres -c "DROP DATABASE IF EXISTS protools;"

# Recreate (will be owned by you)
psql postgres -c "CREATE DATABASE protools;"

# Try again
python manage.py setup_and_runserver
```

---

### Issue: "role 'protools_admin' does not exist" or "Unable to create django_migrations table"

**Cause:** The `dw-django-permissioned-db` package is trying to set table ownership to roles that don't exist in your local database

**Solution 1 - Disable permission management for local dev (Recommended):**

Add these lines to your `protools/protools/settings_overrides.py`:
```python
from protools.settings import DATABASES, admin_db

DATABASES["admin"] = {
    **admin_db,
    "USER": "yourusername",
    "PASSWORD": None
}

# Add these two lines to disable permission management
TABLE_OWNER = None
TABLE_PERMISSIONS = []

# Rest of the file...
DEFAULT_ENABLEMENTS = {...}
protools_CODE_SIGN_KEY = """..."""
```

Then run:
```bash
python manage.py setup_and_runserver
```

**Solution 2 - Create the required roles:**
```bash
psql postgres << EOF
CREATE ROLE protools_admin WITH SUPERUSER;
CREATE ROLE protools_writer;
CREATE ROLE protools_reader;
GRANT protools_admin TO $(whoami);
EOF

python manage.py setup_and_runserver
```

**Solution 3 - Use regular Django migrations:**

Update `settings_overrides.py` to use the default database instead of admin:
```python
# Use default database (not admin)
DATABASES["default"] = {
    "ENGINE": "django.db.backends.postgresql",
    "NAME": "protools",
    "USER": "yourusername",
    "PASSWORD": None,
    "HOST": "localhost",
    "PORT": "5432",
}

# Don't configure DATABASES["admin"] for local dev
```

Then run migrations manually:
```bash
psql postgres -c "DROP DATABASE IF EXISTS protools;"
psql postgres -c "CREATE DATABASE protools;"
python manage.py migrate
python manage.py create_sample_data
python manage.py runserver
```

---

### Issue: "FATAL: database 'protools' does not exist"

**Cause:** Database not created yet

**Solution:**
```bash
psql -U postgres
CREATE DATABASE protools WITH OWNER = postgres;
\q
```

---

---

### Issue: "OperationalError: FATAL: password authentication failed"

**Cause:** Database password not configured correctly

**Solution 1 - Environment Variable:**
```bash
export ADMIN_DB_PASSWORD="password"
python manage.py runserver
```

**Solution 2 - Settings Override:**
```python
# In protools/protools/settings_overrides.py
from protools.settings import DATABASES, admin_db
DATABASES["admin"] = {**admin_db, "PASSWORD": "password"}
```

---

### Issue: PostgreSQL service not starting

**Solution for Homebrew:**
```bash
# Check status
brew services list | grep postgresql

# Stop and restart
brew services stop postgresql@15
brew services start postgresql@15

# Check logs if still failing
tail -f /usr/local/var/log/postgresql@15.log  # Intel
tail -f /opt/homebrew/var/log/postgresql@15.log  # Apple Silicon
```

---

### Issue: Port 8000 already in use

**Cause:** Another service using port 8000

**Solution 1 - Use different port:**
```bash
python manage.py runserver 8001
```

**Solution 2 - Kill existing process:**
```bash
lsof -ti:8000 | xargs kill -9
```

---

### Issue: "ModuleNotFoundError: No module named 'psycopg2'"

**Cause:** PostgreSQL adapter not installed

**Solution:**
```bash
pip install psycopg2-binary
```

If that fails:
```bash
# Install PostgreSQL development headers
brew install postgresql

# Try installing again
pip install psycopg2-binary
```

---

### Issue: Migration fails with permissions error

**Cause:** Database user lacks necessary permissions

**Solution:**
```bash
# Connect to PostgreSQL
psql -U postgres -d protools

# Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE protools TO protools_app;
GRANT ALL PRIVILEGES ON SCHEMA public TO protools_app;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO protools_app;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO protools_app;

\q

# Run migrations again
python manage.py migrate --database admin
```

---

## Next Steps

### Working with protools

**1. Create a partner key for testing:**
```bash
python manage.py dbshell
```
```sql
INSERT INTO protools_partnerkey (partner_key, enabled, expires_at, event_url)
VALUES ('my-test-key', true, null, 'https://events.test.com/v1/');
\q
```

**2. Upload a code file:**
```bash
python manage.py upload_code_file \
    --url http://localhost:8000 \
    --type js \
    --description "Test Core" \
    --file /path/to/your/core.js
```

**3. Update DEFAULT_ENABLEMENTS:**
Edit `protools/settings_overrides.py` to use the file ID returned from upload.

**4. Test the bootstrap endpoint:**
Use the curl command from the verification section with your partner key.

### Development Workflow

**Starting work:**
```bash
cd /Users/coder/repos/bestpass/githubworkspace/protools
source venv/bin/activate
python manage.py runserver
```

**After making model changes:**
```bash
python manage.py makemigrations --name describe_your_changes
python manage.py migrate --database admin
```

**Running tests:**
```bash
python manage.py test
```

**Checking code style:**
```bash
ruff format .
ruff check .
```

### Useful Management Commands

```bash
# Create sample data
python manage.py create_sample_data

# Create Django user (for admin endpoints)
python manage.py create_user

# Upload code file
python manage.py upload_code_file --help

# Setup static data
python manage.py setup_data --help

# Queue ground control command
python manage.py queue_command --help

# Open Django shell
python manage.py shell

# Open database shell
python manage.py dbshell
```

### Monitoring and Debugging

**View logs:**
```bash
# Django logs are output to console by default
python manage.py runserver

# To see SQL queries, edit settings_overrides.py:
DB_QUERY_LOGGING = True
```

**Check database:**
```bash
psql -U postgres -d protools
\dt  # List tables
\d protools_codefile  # Describe table structure
SELECT * FROM protools_partnerkey;  # Query data
```

**Reset database completely:**
```bash
python manage.py init_db
# Type "yes" to confirm
python manage.py migrate --database admin
python manage.py create_sample_data
```

---

## Additional Resources

**Documentation:**
- protools README: `protools/README.md`
- API Documentation: http://localhost:8000/docs (when running)
- Internal Documentation: See `DOCUMENTATION.md` in workspace root

**Internal Resources:**

**External Documentation:**
- Django: https://docs.djangoproject.com/en/5.0/
- PostgreSQL: https://www.postgresql.org/docs/15/
- Python: https://docs.python.org/3.11/

---

## Summary Checklist

### Minimum Required (Quick Start):

- ✅ PostgreSQL 15 installed and running
- ✅ Database 'protools' created
- ✅ Postgres user password set to 'password'
- ✅ Python 3.11 installed
- ✅ Virtual environment created and activated
- ✅ Python dependencies installed (requires AWS credentials)
- ✅ `python manage.py setup_and_runserver` runs successfully
- ✅ Status endpoint returns "pass"

### Optional (Production-like):

- ⬜ Additional roles created (protools_writer, protools_reader)
- ⬜ Application user created (protools_app)
- ⬜ Custom settings_overrides.py configuration
- ⬜ DAPR setup for monitoring

If all minimum items are checked, you're ready to develop! 🚀

---

*Document Version: 1.0*
*Last Updated: October 31, 2025*
*Maintained By: Platform Team*

