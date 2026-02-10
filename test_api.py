import requests
import json
import time

BASE_URL = "http://localhost:5000/api"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name):
    print(f"\n{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.YELLOW}Testing: {name}{Colors.END}")
    print(f"{Colors.BLUE}{'='*60}{Colors.END}")

def print_success(message):
    print(f"{Colors.GREEN}✓ {message}{Colors.END}")

def print_error(message):
    print(f"{Colors.RED}✗ {message}{Colors.END}")

def print_response(response):
    print(f"\nStatus Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

# Global variables to store test data
access_token = None
user_id = None
snippet_id = None
comment_id = None

def test_health_check():
    print_test("Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print_response(response)
    assert response.status_code == 200, "Health check failed"
    print_success("Health check passed")

def test_register_user():
    global access_token, user_id
    print_test("Register New User")
    
    data = {
        "username": f"testuser_{int(time.time())}",
        "email": f"test_{int(time.time())}@example.com",
        "password": "testpassword123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=data)
    print_response(response)
    
    assert response.status_code == 201, "Registration failed"
    result = response.json()
    access_token = result['access_token']
    user_id = result['user']['id']
    print_success(f"User registered successfully. Token: {access_token[:20]}...")

def test_login():
    global access_token
    print_test("Login User")
    
    # First register a user
    username = f"logintest_{int(time.time())}"
    data = {
        "username": username,
        "email": f"{username}@example.com",
        "password": "testpass123"
    }
    requests.post(f"{BASE_URL}/auth/register", json=data)
    
    # Now login
    login_data = {
        "username": username,
        "password": "testpass123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print_response(response)
    
    assert response.status_code == 200, "Login failed"
    print_success("Login successful")

def test_get_current_user():
    print_test("Get Current User Info")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print_response(response)
    
    assert response.status_code == 200, "Get current user failed"
    print_success("Retrieved current user info")

def test_create_snippet():
    global snippet_id
    print_test("Create Code Snippet")
    
    data = {
        "title": "Python Quick Sort Implementation",
        "description": "A clean implementation of the quicksort algorithm in Python",
        "code": """def quicksort(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort(left) + middle + quicksort(right)""",
        "language": "Python",
        "framework": None,
        "tags": ["algorithm", "sorting", "recursion"],
        "is_private": False
    }
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.post(f"{BASE_URL}/snippets", json=data, headers=headers)
    print_response(response)
    
    assert response.status_code == 201, "Snippet creation failed"
    snippet_id = response.json()['snippet']['id']
    print_success(f"Snippet created with ID: {snippet_id}")

def test_get_all_snippets():
    print_test("Get All Public Snippets")
    
    response = requests.get(f"{BASE_URL}/snippets")
    print_response(response)
    
    assert response.status_code == 200, "Get snippets failed"
    print_success(f"Retrieved {len(response.json()['snippets'])} snippets")

def test_get_snippet_by_id():
    print_test("Get Snippet by ID")
    
    response = requests.get(f"{BASE_URL}/snippets/{snippet_id}")
    print_response(response)
    
    assert response.status_code == 200, "Get snippet by ID failed"
    print_success(f"Retrieved snippet {snippet_id}")

def test_search_snippets():
    print_test("Search Snippets")
    
    # Search by language
    response = requests.get(f"{BASE_URL}/snippets?language=Python")
    print_response(response)
    assert response.status_code == 200, "Search by language failed"
    print_success("Search by language successful")
    
    # Search by tags
    response = requests.get(f"{BASE_URL}/snippets?tags=algorithm")
    print_response(response)
    assert response.status_code == 200, "Search by tags failed"
    print_success("Search by tags successful")
    
    # Full text search
    response = requests.get(f"{BASE_URL}/snippets?search=quicksort")
    print_response(response)
    assert response.status_code == 200, "Full text search failed"
    print_success("Full text search successful")

def test_update_snippet():
    print_test("Update Snippet")
    
    data = {
        "title": "Python Quick Sort - Updated",
        "description": "Updated description with time complexity info: O(n log n) average",
        "tags": ["algorithm", "sorting", "recursion", "divide-and-conquer"],
        "version_description": "Added complexity information"
    }
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.put(f"{BASE_URL}/snippets/{snippet_id}", json=data, headers=headers)
    print_response(response)
    
    assert response.status_code == 200, "Update snippet failed"
    print_success("Snippet updated successfully")

def test_rate_snippet():
    print_test("Rate Snippet")
    
    data = {"score": 5}
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.post(f"{BASE_URL}/snippets/{snippet_id}/ratings", json=data, headers=headers)
    print_response(response)
    
    assert response.status_code == 200, "Rating snippet failed"
    print_success("Snippet rated successfully")

def test_add_comment():
    global comment_id
    print_test("Add Comment to Snippet")
    
    data = {"content": "Great implementation! Very clean and readable."}
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.post(f"{BASE_URL}/snippets/{snippet_id}/comments", json=data, headers=headers)
    print_response(response)
    
    assert response.status_code == 201, "Add comment failed"
    comment_id = response.json()['comment']['id']
    print_success(f"Comment added with ID: {comment_id}")

def test_get_comments():
    print_test("Get Snippet Comments")
    
    response = requests.get(f"{BASE_URL}/snippets/{snippet_id}/comments")
    print_response(response)
    
    assert response.status_code == 200, "Get comments failed"
    print_success(f"Retrieved {len(response.json()['comments'])} comments")

def test_get_versions():
    print_test("Get Snippet Versions")
    
    response = requests.get(f"{BASE_URL}/snippets/{snippet_id}/versions")
    print_response(response)
    
    assert response.status_code == 200, "Get versions failed"
    print_success(f"Retrieved {len(response.json()['versions'])} versions")

def test_get_my_snippets():
    print_test("Get My Snippets")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/my-snippets", headers=headers)
    print_response(response)
    
    assert response.status_code == 200, "Get my snippets failed"
    print_success(f"Retrieved {len(response.json()['snippets'])} personal snippets")

def test_get_stats():
    print_test("Get API Statistics")
    
    response = requests.get(f"{BASE_URL}/stats")
    print_response(response)
    
    assert response.status_code == 200, "Get stats failed"
    print_success("Retrieved API statistics")

def test_pagination():
    print_test("Test Pagination")
    
    response = requests.get(f"{BASE_URL}/snippets?page=1&per_page=5")
    print_response(response)
    
    assert response.status_code == 200, "Pagination failed"
    result = response.json()
    assert 'pages' in result and 'current_page' in result
    print_success("Pagination working correctly")

def test_delete_comment():
    print_test("Delete Comment")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.delete(f"{BASE_URL}/snippets/{snippet_id}/comments/{comment_id}", headers=headers)
    print_response(response)
    
    assert response.status_code == 200, "Delete comment failed"
    print_success("Comment deleted successfully")

def test_delete_snippet():
    print_test("Delete Snippet")
    
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.delete(f"{BASE_URL}/snippets/{snippet_id}", headers=headers)
    print_response(response)
    
    assert response.status_code == 200, "Delete snippet failed"
    print_success("Snippet deleted successfully")

def test_error_handling():
    print_test("Error Handling Tests")
    
    # Test unauthorized access
    response = requests.post(f"{BASE_URL}/snippets", json={"title": "test"})
    assert response.status_code == 401, "Unauthorized access not handled"
    print_success("Unauthorized access handled correctly")
    
    # Test missing fields
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.post(f"{BASE_URL}/snippets", json={"title": "test"}, headers=headers)
    assert response.status_code == 400, "Missing fields not validated"
    print_success("Missing fields validation working")
    
    # Test non-existent snippet
    response = requests.get(f"{BASE_URL}/snippets/99999")
    assert response.status_code == 404, "Non-existent resource not handled"
    print_success("Non-existent resource handled correctly")

def run_all_tests():
    print(f"\n{Colors.BLUE}{'='*60}")
    print("CODE SNIPPET API TEST SUITE")
    print(f"{'='*60}{Colors.END}\n")
    
    tests = [
        test_health_check,
        test_register_user,
        test_login,
        test_get_current_user,
        test_create_snippet,
        test_get_all_snippets,
        test_get_snippet_by_id,
        test_search_snippets,
        test_update_snippet,
        test_rate_snippet,
        test_add_comment,
        test_get_comments,
        test_get_versions,
        test_get_my_snippets,
        test_get_stats,
        test_pagination,
        test_delete_comment,
        test_error_handling,
        test_delete_snippet,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print_error(f"Test failed: {str(e)}")
            failed += 1
    
    print(f"\n{Colors.BLUE}{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}{Colors.END}")
    print(f"{Colors.GREEN}Passed: {passed}{Colors.END}")
    print(f"{Colors.RED}Failed: {failed}{Colors.END}")
    print(f"Total: {passed + failed}\n")

if __name__ == "__main__":
    print(f"{Colors.YELLOW}Make sure the Flask API is running on http://localhost:5000{Colors.END}\n")
    time.sleep(1)
    run_all_tests()
