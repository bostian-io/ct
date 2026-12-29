import requests

def print_anatomy(response):
    """Print both sides of a completed request."""
    request = response.request

    print("=" * 60)
    print("\n--- REQUEST ---")
    print(f"Method: {request.method}")
    print(f"URL:    {request.url}")
    print("\nRequest Headers:")
    for key, value in request.headers.items():
        print(f"  {key}: {value}")
    print(f"\nRequest Body: {request.body}")

    print("\n--- RESPONSE ---")
    print(f"Status: {response.status_code} {response.reason}")
    print("\nResponse Headers:")
    for key, value in response.headers.items():
        print(f"  {key}: {value}")
    print("\nResponse Body:")
    print(response.text)

    print(f"\nElapsed: {response.elapsed.total_seconds() * 1000:.0f} ms\n")

# GET — get from a specific user
response = requests.get("https://jsonplaceholder.typicode.com/users/1", headers={"X-Custom-Header": "learning-apis"})
print_anatomy(response)

# POST — create new post
response = requests.post("https://jsonplaceholder.typicode.com/posts", json={"title": "Lifecycle Demo", "body": "Testing the full cycle", "userId": 1}, headers={"X-Custom-Header": "learning-apis"})
print_anatomy(response)

# PATCH — update post title
response = requests.patch("https://jsonplaceholder.typicode.com/posts/1", json={"title": "Updated Title"}, headers={"X-Custom-Header": "learning-apis"})
print_anatomy(response)