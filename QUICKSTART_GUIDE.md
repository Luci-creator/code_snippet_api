# Quick Start Guide - Code Snippet API

## 🚀 Get Started in 4 Steps

### Step 0: Set Up PostgreSQL Database
```bash
# Quick setup (Linux/Mac)
chmod +x setup_database.sh
./setup_database.sh

# Or manually
sudo -u postgres psql -f setup_database.sql
```

See [POSTGRESQL_SETUP.md](POSTGRESQL_SETUP.md) for detailed instructions.

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start the API Server
```bash
python app.py
```

The server will start on `http://localhost:5000`

### Step 3: Test the API

#### Option A: Run the Demo Script (Recommended for First-Time Users)
```bash
# In a new terminal window
python quickstart.py
```

This will:
- Create a demo user
- Add sample snippets in Python, JavaScript, React, and SQL
- Demonstrate search, filtering, rating, and commenting
- Show version control in action
- Display API statistics

#### Option B: Run the Full Test Suite
```bash
python test_api.py
```

This comprehensive test suite validates all API endpoints.

#### Option C: Use Postman
1. Import `postman_collection.json` into Postman
2. The collection includes all endpoints with examples
3. Run the "Register User" request first to get a token
4. Other requests will automatically use the token

---

## 📖 Common Use Cases

### 1. Create Your First Snippet
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "yourname",
    "email": "your@email.com",
    "password": "yourpassword"
  }'

# Save the access_token from the response

curl -X POST http://localhost:5000/api/snippets \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "title": "My First Snippet",
    "description": "A helpful code snippet",
    "code": "console.log(\"Hello World\");",
    "language": "JavaScript",
    "tags": ["basics", "hello-world"],
    "is_private": false
  }'
```

### 2. Search for Python Snippets
```bash
curl "http://localhost:5000/api/snippets?language=Python"
```

### 3. Find Snippets with Specific Tags
```bash
curl "http://localhost:5000/api/snippets?tags=algorithm,sorting"
```

### 4. Full-Text Search
```bash
curl "http://localhost:5000/api/snippets?search=authentication"
```

### 5. Rate a Snippet
```bash
curl -X POST http://localhost:5000/api/snippets/1/ratings \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"score": 5}'
```

### 6. Add a Comment
```bash
curl -X POST http://localhost:5000/api/snippets/1/comments \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{"content": "Great snippet!"}'
```

---

## 🎯 API Endpoints Quick Reference

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register` | Register new user | No |
| POST | `/api/auth/login` | Login user | No |
| GET | `/api/auth/me` | Get current user | Yes |
| GET | `/api/snippets` | Get all snippets (with filters) | No |
| POST | `/api/snippets` | Create snippet | Yes |
| GET | `/api/snippets/{id}` | Get snippet by ID | No* |
| PUT | `/api/snippets/{id}` | Update snippet | Yes |
| DELETE | `/api/snippets/{id}` | Delete snippet | Yes |
| GET | `/api/snippets/{id}/versions` | Get version history | No* |
| POST | `/api/snippets/{id}/ratings` | Rate snippet | Yes |
| GET | `/api/snippets/{id}/comments` | Get comments | No* |
| POST | `/api/snippets/{id}/comments` | Add comment | Yes |
| GET | `/api/my-snippets` | Get your snippets | Yes |
| GET | `/api/stats` | Get API statistics | No |
| GET | `/api/health` | Health check | No |

*Requires auth for private snippets

---

## 🔍 Advanced Filtering

Combine multiple filters:
```bash
curl "http://localhost:5000/api/snippets?language=Python&tags=algorithm&sort_by=rating&order=desc&page=1&per_page=10"
```

Available filters:
- `language` - Filter by programming language
- `framework` - Filter by framework
- `tags` - Filter by tags (comma-separated)
- `search` - Full-text search
- `author` - Filter by username
- `sort_by` - Sort field (created_at, updated_at, rating)
- `order` - Sort order (asc, desc)
- `page` - Page number
- `per_page` - Items per page

---

## 💡 Tips & Tricks

### Private vs Public Snippets
- Set `"is_private": true` to keep snippets private
- Only you can view/edit your private snippets
- Public snippets can be viewed by anyone but only edited by the owner

### Version Control
- Every time you update the `code` field, a new version is created
- View version history with `/api/snippets/{id}/versions`
- Use `version_description` when updating to document changes

### Tags
- Use lowercase tags for consistency
- Separate multiple tags with commas
- Common tags: algorithm, api, auth, database, frontend, backend

### Search Optimization
- Tags are indexed for fast filtering
- Full-text search looks in title, description, and code
- Use specific languages/frameworks for better results

---

## 🛠️ Troubleshooting

### API won't start?
- Check if port 5000 is already in use
- Make sure all dependencies are installed: `pip install -r requirements.txt`

### Tests failing?
- Make sure the API is running first: `python app.py`
- Run tests in a separate terminal

### Authentication errors?
- Check that you're including the Authorization header
- Verify the token hasn't expired (24-hour expiry)
- Re-login to get a fresh token

### Can't see your snippet?
- Check if it's marked as private
- Verify you're logged in with the correct user
- Try accessing `/api/my-snippets` to see all your snippets

---

## 📚 Next Steps

1. Read the full [README.md](README.md) for complete documentation
2. Explore the [Postman Collection](postman_collection.json) for interactive testing
3. Check out the test suite in [test_api.py](test_api.py) for code examples
4. See [app.py](app.py) for implementation details

---

## 🤝 Need Help?

- Check the test scripts for working examples
- Review the Postman collection for request formats
- Examine response codes: 200/201 = success, 400 = bad request, 401 = unauthorized, 403 = forbidden, 404 = not found

Happy coding! 🎉
