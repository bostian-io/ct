import requests

def create_auth_headers(credential, auth_type):
    headers = {}
    if auth_type == "token":
        headers["Authorization"] = f"Bearer {credential}"
    elif auth_type == "api-key":
        headers["x-api-key"] = credential
    else:
        raise ValueError(f"Unknown auth type: {auth_type}")
    
def make_authenticated_request(url, token=None, auth_type="token"):
    """Make a request and handle auth-related errors."""
    headers = {}
    if token:
        headers = create_auth_headers(token, auth_type)
    
    response = requests.get(url, headers=headers)
    
    if response.status_code == 200:
        print(f"  ✓ 200 Success: got {len(response.text)} bytes")
    elif response.status_code == 401:
        print("  ✗ 401 Unauthorized: token missing or invalid")
        print("    → Check: Is the token included? Is it expired?")
    elif response.status_code == 403:
        print("  ✗ 403 Forbidden: authenticated but not authorized")
        print("    → Check: Does this user have the right permissions?")
    else:
        print(f"  ? Status {response.status_code}: {response.reason}")

print("Unauthenticated request:")
make_authenticated_request("https://api.github.com/user")

print("\nUnauthenticated request:")
make_authenticated_request("https://api.github.com/users/octocat")

print("\nOAuth request:")
try:
    make_authenticated_request("https://api.github.com/users/octocat", "dummy-token", "oauth")
except ValueError as e:
    print(f"  ✗ Error flagged: {e}")