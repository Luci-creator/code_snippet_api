-- PostgreSQL Database Setup Script
-- Run this file if you prefer manual setup: psql -U postgres -f setup_database.sql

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

-- Display success message
\echo 'Database setup completed successfully!'
\echo 'Database: code_snippets_db'
\echo 'User: snippet_user'
\echo 'Connection: postgresql://snippet_user:snippet_pass@localhost:5432/code_snippets_db'
