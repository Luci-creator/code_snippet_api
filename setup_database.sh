#!/bin/bash

# PostgreSQL Database Setup Script for Code Snippet API
# This script creates the database and user for the application

echo "=================================================="
echo "Code Snippet API - PostgreSQL Database Setup"
echo "=================================================="
echo ""

# Configuration
DB_NAME="code_snippets_db"
DB_USER="snippet_user"
DB_PASSWORD="snippet_pass"

echo "This script will create:"
echo "  - Database: $DB_NAME"
echo "  - User: $DB_USER"
echo "  - Password: $DB_PASSWORD"
echo ""
echo "Make sure PostgreSQL is installed and running."
echo "You may need to run this script with sudo or as postgres user."
echo ""
read -p "Continue? (y/n) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Setup cancelled."
    exit 1
fi

echo ""
echo "Creating database and user..."
echo ""

# Create user and database
sudo -u postgres psql << EOSQL
-- Create user if not exists
DO \$\$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_user WHERE usename = '$DB_USER') THEN
        CREATE USER $DB_USER WITH PASSWORD '$DB_PASSWORD';
    END IF;
END
\$\$;

-- Create database if not exists
SELECT 'CREATE DATABASE $DB_NAME OWNER $DB_USER'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = '$DB_NAME')\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE $DB_NAME TO $DB_USER;

-- Connect to the database and grant schema privileges
\c $DB_NAME
GRANT ALL ON SCHEMA public TO $DB_USER;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO $DB_USER;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO $DB_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO $DB_USER;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO $DB_USER;

EOSQL

if [ $? -eq 0 ]; then
    echo ""
    echo "✓ Database setup completed successfully!"
    echo ""
    echo "Database connection details:"
    echo "  Host: localhost"
    echo "  Port: 5432"
    echo "  Database: $DB_NAME"
    echo "  User: $DB_USER"
    echo "  Password: $DB_PASSWORD"
    echo ""
    echo "Connection string:"
    echo "  postgresql://$DB_USER:$DB_PASSWORD@localhost:5432/$DB_NAME"
    echo ""
    echo "You can now start the application with: python app.py"
    echo "The tables will be created automatically on first run."
else
    echo ""
    echo "✗ Database setup failed!"
    echo ""
    echo "Troubleshooting:"
    echo "  1. Make sure PostgreSQL is installed and running"
    echo "  2. Try running: sudo systemctl status postgresql"
    echo "  3. You may need to edit pg_hba.conf for authentication"
    echo "  4. Or run commands manually as postgres user"
fi
