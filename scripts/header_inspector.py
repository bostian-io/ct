import requests
import json

# === get requests ===
def print_headers(url):
    """Takes a url, does a GET request, and prints specific headers."""
    response = requests.get(url)
    print("\n=== Specific Response Headers ===")
    print(f"    Content-Type: {response.headers['Content-Type']}")
    print(f"    Content-Length: {response.headers.get('Content-Length', 'Not specified')}")
    print(f"    Cache-control: {response.headers.get('Cache-Control', 'Not specified')}")
    print(f"    X-ratelimit-limit: {response.headers.get('x-ratelimit-limit', 'Not specified')}")
    print(f"    X-ratelimit-remaining: {response.headers.get('x-ratelimit-remaining', 'Not specified')}")
    print(f"    X-ratelimit-reset: {response.headers.get('x-ratelimit-reset', 'Not specified')}")
    print(f"    Total number of response headers: {len(response.headers)}")

print_headers("https://jsonplaceholder.typicode.com/posts/1")
print_headers("https://jsonplaceholder.typicode.com/users/1")
print_headers("https://httpbin.org/get")

# === post request ===
response = requests.post("https://httpbin.org/post", json={"title": "test", "body": "test_body", "userId": 1}, headers={"X-student-name": "Philip B"})

print("\n=== Request Headers Inspection ===")
for key, value in response.request.headers.items():
    print(f"    {key}: {value}")