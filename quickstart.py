"""
Quick Start Script for Code Snippet API
This script demonstrates all API features with sample data
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000/api"

def print_section(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")

def pretty_print(data):
    print(json.dumps(data, indent=2))

# Global variables
token = None
user_data = None

print_section("CODE SNIPPET API - QUICK START DEMO")

# 1. Register a new user
print_section("1. Registering a new user")
register_data = {
    "username": f"demo_user_{int(time.time())}",
    "email": f"demo_{int(time.time())}@example.com",
    "password": "demopass123"
}
response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
result = response.json()
token = result['access_token']
user_data = result['user']
print(f"✓ User created: {user_data['username']}")
print(f"✓ Token: {token[:30]}...")

# 2. Create sample snippets
print_section("2. Creating sample code snippets")

snippets_data = [
    {
        "title": "Python List Comprehension",
        "description": "Efficient way to create lists in Python",
        "code": "squares = [x**2 for x in range(10)]",
        "language": "Python",
        "tags": ["python", "basics", "list-comprehension"],
        "is_private": False
    },
    {
        "title": "JavaScript Promise Example",
        "description": "Handling asynchronous operations",
        "code": """const fetchData = async () => {
  try {
    const response = await fetch('https://api.example.com/data');
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error:', error);
  }
};""",
        "language": "JavaScript",
        "framework": "Node.js",
        "tags": ["javascript", "async", "promises"],
        "is_private": False
    },
    {
        "title": "React useState Hook",
        "description": "State management in React functional components",
        "code": """import { useState } from 'react';

function Counter() {
  const [count, setCount] = useState(0);
  return (
    <button onClick={() => setCount(count + 1)}>
      Count: {count}
    </button>
  );
}""",
        "language": "JavaScript",
        "framework": "React",
        "tags": ["react", "hooks", "state"],
        "is_private": False
    },
    {
        "title": "SQL Join Query",
        "description": "Common SQL join pattern",
        "code": """SELECT users.name, orders.total
FROM users
INNER JOIN orders ON users.id = orders.user_id
WHERE orders.status = 'completed';""",
        "language": "SQL",
        "tags": ["sql", "database", "joins"],
        "is_private": False
    },
    {
        "title": "Private API Key Helper",
        "description": "My personal utility for API authentication",
        "code": "API_KEY = 'super-secret-key'\nheaders = {'Authorization': f'Bearer {API_KEY}'}",
        "language": "Python",
        "tags": ["api", "auth"],
        "is_private": True
    }
]

headers = {"Authorization": f"Bearer {token}"}
created_snippets = []

for snippet_data in snippets_data:
    response = requests.post(f"{BASE_URL}/snippets", json=snippet_data, headers=headers)
    if response.status_code == 201:
        snippet = response.json()['snippet']
        created_snippets.append(snippet)
        privacy = "🔒 Private" if snippet['is_private'] else "🌐 Public"
        print(f"✓ Created: {snippet['title']} ({snippet['language']}) {privacy}")

# 3. Search and filter snippets
print_section("3. Searching and filtering snippets")

print("Searching for Python snippets:")
response = requests.get(f"{BASE_URL}/snippets?language=Python")
results = response.json()
print(f"✓ Found {results['total']} Python snippets")

print("\nSearching for snippets with tag 'react':")
response = requests.get(f"{BASE_URL}/snippets?tags=react")
results = response.json()
for snippet in results['snippets']:
    print(f"  - {snippet['title']}")

print("\nFull-text search for 'async':")
response = requests.get(f"{BASE_URL}/snippets?search=async")
results = response.json()
print(f"✓ Found {results['total']} snippets containing 'async'")

# 4. Update a snippet (with version control)
print_section("4. Updating a snippet (creates new version)")

snippet_id = created_snippets[0]['id']
update_data = {
    "description": "UPDATED: Even more efficient way to create lists",
    "tags": ["python", "basics", "list-comprehension", "updated"],
    "version_description": "Added more context to description"
}
response = requests.put(f"{BASE_URL}/snippets/{snippet_id}", json=update_data, headers=headers)
if response.status_code == 200:
    updated = response.json()['snippet']
    print(f"✓ Updated snippet: {updated['title']}")
    print(f"✓ Version: {updated['version']}")

# 5. Check version history
print_section("5. Viewing version history")

response = requests.get(f"{BASE_URL}/snippets/{snippet_id}/versions")
versions = response.json()['versions']
print(f"✓ Snippet has {len(versions)} versions:")
for v in versions:
    print(f"  - Version {v['version_number']}: {v['description']}")

# 6. Rate snippets
print_section("6. Rating snippets")

for i, snippet in enumerate(created_snippets[:3]):
    if not snippet['is_private']:
        rating = 5 if i == 0 else 4
        response = requests.post(
            f"{BASE_URL}/snippets/{snippet['id']}/ratings",
            json={"score": rating},
            headers=headers
        )
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Rated '{snippet['title']}': {rating}/5 stars (avg: {result['average_rating']})")

# 7. Add comments
print_section("7. Adding comments")

comments = [
    "This is really helpful, thanks!",
    "Great example, I use this pattern all the time.",
    "Could you add error handling to this?"
]

for i, snippet in enumerate(created_snippets[:3]):
    if not snippet['is_private']:
        response = requests.post(
            f"{BASE_URL}/snippets/{snippet['id']}/comments",
            json={"content": comments[i]},
            headers=headers
        )
        if response.status_code == 201:
            print(f"✓ Added comment to '{snippet['title']}'")

# 8. View my personal snippets
print_section("8. Viewing my personal snippets")

response = requests.get(f"{BASE_URL}/my-snippets", headers=headers)
my_snippets = response.json()['snippets']
print(f"✓ You have {len(my_snippets)} snippets:")
for snippet in my_snippets:
    privacy = "🔒 Private" if snippet['is_private'] else "🌐 Public"
    rating = f"⭐ {snippet['rating']}" if snippet['rating'] else "No ratings yet"
    comments_count = f"💬 {snippet['total_comments']}" if snippet['total_comments'] else "No comments"
    print(f"  - {snippet['title']} ({snippet['language']}) {privacy} | {rating} | {comments_count}")

# 9. Get API statistics
print_section("9. API Statistics")

response = requests.get(f"{BASE_URL}/stats")
stats = response.json()
print(f"✓ Total public snippets: {stats['total_snippets']}")
print(f"✓ Total users: {stats['total_users']}")
print(f"\nSnippets by language:")
for lang in stats['languages']:
    print(f"  - {lang['language']}: {lang['count']}")

print("\nTop rated snippets:")
for snippet in stats['top_rated_snippets'][:3]:
    rating = snippet['rating'] if snippet['rating'] else 'N/A'
    print(f"  - {snippet['title']} ({snippet['language']}) - Rating: {rating}")

# 10. Pagination example
print_section("10. Pagination Example")

response = requests.get(f"{BASE_URL}/snippets?per_page=2&page=1")
result = response.json()
print(f"✓ Page 1 of {result['pages']} (showing {len(result['snippets'])} of {result['total']} total snippets)")

# Summary
print_section("DEMO COMPLETE!")
print(f"""
Summary of what we did:
✓ Registered a user and got JWT token
✓ Created {len(created_snippets)} code snippets (including 1 private)
✓ Searched and filtered snippets by language and tags
✓ Updated a snippet and created a new version
✓ Viewed version history
✓ Rated snippets (5-star system)
✓ Added comments to snippets
✓ Viewed personal snippet collection
✓ Retrieved API statistics
✓ Demonstrated pagination

Your credentials for testing:
Username: {user_data['username']}
Password: demopass123
Token: {token[:50]}...

You can now:
- Import the Postman collection (postman_collection.json) for interactive testing
- Run the full test suite: python test_api.py
- Explore the API documentation in README.md
""")

print(f"\n{'='*60}\n")
