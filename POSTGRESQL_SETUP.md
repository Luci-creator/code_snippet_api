# PostgreSQL Setup Guide

This guide will help you set up PostgreSQL for the Code Snippet API.

## 📋 Prerequisites

You need PostgreSQL installed on your system. The API is configured to use:
- **Database Name**: `code_snippets_db`
- **Username**: `snippet_user`
- **Password**: `snippet_pass`
- **Host**: `localhost`
- **Port**: `5432`

## 🔧 Installation

### On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### On macOS (using Homebrew):
```bash
brew install postgresql@14
brew services start postgresql@14
```

### On Windows:
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Run the installer
3. Remember the password you set for the postgres user
4. Start PostgreSQL service from Services or pgAdmin

### Using Docker:
```bash
docker run --name postgres-snippets \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_USER=postgres \
  -p 5432:5432 \
  -d postgres:14
```

## 🗄️ Database Setup

You have **three options** to set up the database:

### Option 1: Automated Setup Script (Recommended for Linux/Mac)

```bash
chmod +x setup_database.sh
./setup_database.sh
```

This script will:
- Create the `code_snippets_db` database
- Create the `snippet_user` user with password
- Grant all necessary privileges

### Option 2: SQL Script

```bash
sudo -u postgres psql -f setup_database.sql
```

Or on Windows/Mac:
```bash
psql -U postgres -f setup_database.sql
```

### Option 3: Manual Setup

Connect to PostgreSQL as the postgres user:

```bash
sudo -u postgres psql
```

Or on Windows/Mac:
```bash
psql -U postgres
```

Then run these commands:

```sql
-- Create user
CREATE USER snippet_user WITH PASSWORD 'snippet_pass';

-- Create database
CREATE DATABASE code_snippets_db OWNER snippet_user;

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE code_snippets_db TO snippet_user;

-- Connect to the database
\c code_snippets_db

-- Grant schema privileges
GRANT ALL ON SCHEMA public TO snippet_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO snippet_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO snippet_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO snippet_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO snippet_user;

-- Exit
\q
```

## 🔐 Custom Configuration

If you want to use different credentials, update these files:

### 1. Environment Variables (Recommended)

Create a `.env` file:
```bash
DATABASE_URL=postgresql://your_user:your_password@localhost:5432/your_database
JWT_SECRET_KEY=your-super-secret-key
```

### 2. Or modify app.py directly

Find this line in `app.py`:
```python
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'postgresql://snippet_user:snippet_pass@localhost:5432/code_snippets_db'
)
```

Change the default connection string to your credentials.

## ✅ Verify Installation

1. **Check PostgreSQL is running:**
```bash
sudo systemctl status postgresql  # Linux
brew services list  # macOS
# Or check Services app on Windows
```

2. **Test database connection:**
```bash
psql -U snippet_user -d code_snippets_db -h localhost
```

Enter password: `snippet_pass`

If you can connect, you're all set!

3. **Test from Python:**
```python
from sqlalchemy import create_engine

engine = create_engine('postgresql://snippet_user:snippet_pass@localhost:5432/code_snippets_db')
connection = engine.connect()
print("✓ Connected successfully!")
connection.close()
```

## 🚀 Running the Application

Once PostgreSQL is set up:

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

2. **Start the application:**
```bash
python app.py
```

The application will automatically create all necessary tables on first run.

3. **Verify tables were created:**
```bash
psql -U snippet_user -d code_snippets_db -h localhost -c "\dt"
```

You should see: `user`, `snippet`, `snippet_version`, `rating`, `comment`

## 🔧 Troubleshooting

### "psql: FATAL: Peer authentication failed"

Edit PostgreSQL's `pg_hba.conf`:

```bash
sudo nano /etc/postgresql/14/main/pg_hba.conf
```

Change:
```
local   all   all   peer
```

To:
```
local   all   all   md5
```

Then restart PostgreSQL:
```bash
sudo systemctl restart postgresql
```

### "password authentication failed"

Make sure you're using the correct password. Reset it:

```sql
sudo -u postgres psql
ALTER USER snippet_user WITH PASSWORD 'snippet_pass';
\q
```

### "database does not exist"

Make sure you ran the setup script or created the database manually.

### "relation does not exist"

The application creates tables automatically. Just start it:
```bash
python app.py
```

### Port 5432 already in use

Another PostgreSQL instance is running, or check:
```bash
sudo lsof -i :5432
```

### Connection refused

PostgreSQL might not be running:
```bash
sudo systemctl start postgresql  # Linux
brew services start postgresql@14  # macOS
```

## 🐳 Docker Alternative

If you prefer using Docker for PostgreSQL:

```bash
# Start PostgreSQL in Docker
docker run --name postgres-snippets \
  -e POSTGRES_DB=code_snippets_db \
  -e POSTGRES_USER=snippet_user \
  -e POSTGRES_PASSWORD=snippet_pass \
  -p 5432:5432 \
  -d postgres:14

# Verify it's running
docker ps

# View logs
docker logs postgres-snippets
```

Then run the application normally with `python app.py`

## 📊 Database Management Tools

### Command Line:
- **psql**: Built-in PostgreSQL CLI
  ```bash
  psql -U snippet_user -d code_snippets_db
  ```

### GUI Tools:
- **pgAdmin**: https://www.pgadmin.org/
- **DBeaver**: https://dbeaver.io/
- **DataGrip**: https://www.jetbrains.com/datagrip/
- **TablePlus**: https://tableplus.com/

## 🔄 Migration from SQLite

If you were using the SQLite version:

1. The database schema is identical
2. Export data from SQLite (if needed)
3. Set up PostgreSQL using this guide
4. Import data to PostgreSQL (if you have existing data)
5. Update connection string
6. Restart the application

## 🛡️ Security Best Practices

For **production** deployments:

1. **Change default credentials:**
   - Use strong passwords
   - Store in environment variables
   - Never commit to version control

2. **Restrict network access:**
   ```bash
   # In pg_hba.conf, limit connections
   host  code_snippets_db  snippet_user  127.0.0.1/32  md5
   ```

3. **Use SSL connections:**
   ```python
   DATABASE_URL=postgresql://user:pass@host:5432/db?sslmode=require
   ```

4. **Regular backups:**
   ```bash
   pg_dump -U snippet_user code_snippets_db > backup.sql
   ```

5. **Monitor connections:**
   ```sql
   SELECT * FROM pg_stat_activity WHERE datname = 'code_snippets_db';
   ```

## 📚 Useful PostgreSQL Commands

```sql
-- List all databases
\l

-- List all tables
\dt

-- Describe a table
\d snippet

-- View table data
SELECT * FROM snippet LIMIT 10;

-- Count records
SELECT COUNT(*) FROM snippet;

-- Check active connections
SELECT * FROM pg_stat_activity;

-- Database size
SELECT pg_size_pretty(pg_database_size('code_snippets_db'));

-- Quit
\q
```

## 🎯 Next Steps

Once PostgreSQL is set up:

1. Read the [QUICKSTART_GUIDE.md](QUICKSTART_GUIDE.md)
2. Run `python app.py` to start the server
3. Run `python quickstart.py` to see the demo
4. Run `python test_api.py` to run tests

Happy coding! 🚀
