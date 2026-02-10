# Code Snippet API

A comprehensive Flask-based REST API for storing, organizing, and retrieving reusable code snippets. This API provides a centralized repository for code fragments with advanced features like version control, ratings, comments, and authentication.

## Features

### Core Functionality
- ✅ **CRUD Operations** - Create, Read, Update, Delete code snippets
- ✅ **User Authentication** - JWT-based authentication system
- ✅ **Private/Public Snippets** - Control snippet visibility
- ✅ **Rich Metadata** - Tags, descriptions, language, framework support
- ✅ **Advanced Search** - Filter by language, framework, tags, or full-text search
- ✅ **Pagination** - Efficient data retrieval with pagination support

### Advanced Features
- ✅ **Version Control** - Track changes to snippets over time
- ✅ **Rating System** - 5-star rating system for snippets
- ✅ **Comments** - Collaborative discussion on snippets
- ✅ **Statistics** - API usage statistics and top-rated snippets
- ✅ **Sorting** - Sort by creation date, update date, or rating

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL 12+ (installed and running)
- pip

### Setup

1. **Set up PostgreSQL database**

See [POSTGRESQL_SETUP.md](POSTGRESQL_SETUP.md) for detailed instructions.

Quick setup:
```bash
# Run the automated setup script (Linux/Mac)
chmod +x setup_database.sh
./setup_database.sh

# Or manually with SQL
sudo -u postgres psql -f setup_database.sql
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment (optional)**
```bash
cp .env.example .env
# Edit .env with your database credentials if different from defaults
```

4. **Run the application**
```bash
python app.py
```

The API will be available at `http://localhost:5000`

Tables will be created automatically on first run.

## API Documentation

### Authentication Endpoints

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "username": "johndoe",
  "email": "john@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "created_at": "2024-01-15T10:30:00"
  },
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "username": "johndoe",
  "password": "securepassword"
}
```

#### Get Current User
```http
GET /api/auth/me
Authorization: Bearer <token>
```

### Snippet Endpoints

#### Get All Snippets (with filtering)
```http
GET /api/snippets?language=Python&tags=algorithm&search=sort&page=1&per_page=10
```

**Query Parameters:**
- `language` - Filter by programming language
- `framework` - Filter by framework
- `tags` - Filter by tags (comma-separated)
- `search` - Full-text search in title, description, and code
- `author` - Filter by username
- `sort_by` - Sort by field (created_at, updated_at, rating)
- `order` - Sort order (asc, desc)
- `page` - Page number (default: 1)
- `per_page` - Items per page (default: 10)

#### Get Snippet by ID
```http
GET /api/snippets/{snippet_id}
```

#### Create Snippet
```http
POST /api/snippets
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Python Quick Sort",
  "description": "Efficient sorting algorithm implementation",
  "code": "def quicksort(arr):\n    ...",
  "language": "Python",
  "framework": null,
  "tags": ["algorithm", "sorting"],
  "is_private": false
}
```

#### Update Snippet
```http
PUT /api/snippets/{snippet_id}
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated Title",
  "description": "Updated description",
  "code": "updated code",
  "tags": ["new", "tags"],
  "version_description": "What changed in this version"
}
```

#### Delete Snippet
```http
DELETE /api/snippets/{snippet_id}
Authorization: Bearer <token>
```

### Version Control Endpoints

#### Get All Versions
```http
GET /api/snippets/{snippet_id}/versions
```

#### Get Specific Version
```http
GET /api/snippets/{snippet_id}/versions/{version_number}
```

### Rating Endpoints

#### Rate a Snippet
```http
POST /api/snippets/{snippet_id}/ratings
Authorization: Bearer <token>
Content-Type: application/json

{
  "score": 5
}
```

**Note:** Score must be between 1-5. Users can update their rating by submitting again.

### Comment Endpoints

#### Get Comments
```http
GET /api/snippets/{snippet_id}/comments
```

#### Add Comment
```http
POST /api/snippets/{snippet_id}/comments
Authorization: Bearer <token>
Content-Type: application/json

{
  "content": "Great snippet! Very helpful."
}
```

#### Delete Comment
```http
DELETE /api/snippets/{snippet_id}/comments/{comment_id}
Authorization: Bearer <token>
```

### User Endpoints

#### Get My Snippets
```http
GET /api/my-snippets
Authorization: Bearer <token>
```

### Statistics Endpoint

#### Get API Stats
```http
GET /api/stats
```

**Response:**
```json
{
  "total_snippets": 150,
  "total_users": 45,
  "languages": [
    {"language": "Python", "count": 60},
    {"language": "JavaScript", "count": 40}
  ],
  "top_rated_snippets": [...]
}
```

### Health Check

```http
GET /api/health
```

## Running Tests

The project includes a comprehensive test suite that covers all API endpoints.

```bash
# Make sure the API is running first
python app.py

# In another terminal, run the tests
python test_api.py
```

The test suite will:
- Test all authentication flows
- Create, read, update, and delete snippets
- Test search and filtering
- Test version control
- Test ratings and comments
- Test error handling
- Verify pagination

## Database Schema

### User Table
- id (Primary Key)
- username (Unique)
- email (Unique)
- password_hash
- created_at

### Snippet Table
- id (Primary Key)
- title
- description
- code
- language
- framework
- tags (comma-separated)
- is_private
- version
- created_at
- updated_at
- user_id (Foreign Key)

### SnippetVersion Table
- id (Primary Key)
- snippet_id (Foreign Key)
- version_number
- code
- description
- created_at

### Rating Table
- id (Primary Key)
- score (1-5)
- snippet_id (Foreign Key)
- user_id (Foreign Key)
- created_at
- Unique constraint on (snippet_id, user_id)

### Comment Table
- id (Primary Key)
- content
- snippet_id (Foreign Key)
- user_id (Foreign Key)
- created_at

## Security Features

- **Password Hashing** - Using Werkzeug's security functions
- **JWT Authentication** - Secure token-based authentication
- **Private Snippets** - Access control for private snippets
- **Owner Verification** - Users can only modify/delete their own content

## Example Use Cases

### 1. Team Knowledge Base
Store commonly used code patterns that team members can search and reuse.

### 2. Personal Code Library
Organize your personal collection of useful code snippets with tags and descriptions.

### 3. Code Sharing Platform
Share snippets publicly, allow others to rate and comment, fostering collaboration.

### 4. Learning Resource
Track different versions of code as you learn and improve implementations.

## Configuration

### Environment Variables
- `JWT_SECRET_KEY` - Secret key for JWT token generation (change in production!)

### Database
- Default: PostgreSQL (`code_snippets_db`)
- Connection: `postgresql://snippet_user:snippet_pass@localhost:5432/code_snippets_db`
- See [POSTGRESQL_SETUP.md](POSTGRESQL_SETUP.md) for setup instructions

## Production Deployment Tips

1. **Set up PostgreSQL database**
   - Use a managed PostgreSQL service (AWS RDS, Google Cloud SQL, Azure Database)
   - Or set up your own PostgreSQL server
   - See [POSTGRESQL_SETUP.md](POSTGRESQL_SETUP.md) for details

2. **Change the JWT Secret Key**
   ```bash
   export JWT_SECRET_KEY="your-super-secret-key-here"
   ```

3. **Set Database URL**
   ```bash
   export DATABASE_URL="postgresql://user:pass@host:5432/database"
   ```

3. **Disable Debug Mode**
   ```python
   app.run(debug=False)
   ```

4. **Use Production WSGI Server**
   ```bash
   pip install gunicorn
   gunicorn -w 4 app:app
   ```

5. **Add CORS if needed for web frontends**
   ```bash
   pip install flask-cors
   ```

6. **Implement Rate Limiting**
   ```bash
   pip install flask-limiter
   ```

7. **Add HTTPS** - Use nginx or similar reverse proxy

## Future Enhancements

- [ ] Syntax highlighting support
- [ ] Code execution sandbox
- [ ] Snippet forking/cloning
- [ ] Collections/folders for organizing snippets
- [ ] Export snippets (JSON, Markdown)
- [ ] Import from GitHub Gists
- [ ] Email notifications
- [ ] OAuth integration (GitHub, Google)
- [ ] Snippet sharing with custom URLs
- [ ] Code quality metrics integration

## License

This project is provided as-is for educational and development purposes.

## Support

For issues or questions, please check the test suite for examples of proper API usage.
