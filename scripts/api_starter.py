import requests
from typing import Optional


class APIClient:
    """Base class for API clients. Extend this for each specific API."""

    def __init__(self, base_url: str, default_headers: Optional[dict] = None):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update(default_headers or {})

    def _url(self, path: str) -> str:
        """Combine base_url with a path without creating a double slash."""
        return f"{self.base_url}/{path.lstrip('/')}"

    def _request(self, method: str, path: str, **kwargs):
        response = self.session.request(method, self._url(path), **kwargs)
        response.raise_for_status()
        return response
    
    def get(self, path: str, **kwargs):
        return self._request("GET", path, **kwargs)

    def post(self, path: str, **kwargs):
        return self._request("POST", path, **kwargs)

    def patch(self, path: str, **kwargs):
        return self._request("PATCH", path, **kwargs)

    def delete(self, path: str, **kwargs):
        return self._request("DELETE", path, **kwargs)


class JSONPlaceholderClient(APIClient):
    """Client for https://jsonplaceholder.typicode.com"""

    def __init__(self):
        super().__init__(
            "https://jsonplaceholder.typicode.com", default_headers={"Accept": "application/json"},
        )

    def get_user(self, user_id: int) -> dict:
        """Fetch a single user by ID."""
        response = self.get(f"/users/{user_id}")
        return response.json()

    def get_user_posts(self, user_id: int) -> list:
        """Fetch all posts for a specific user."""
        response = self.get(f"/users/{user_id}/posts")
        return response.json()

    def create_post(self, user_id: int, title: str, body: str) -> dict:
        """Create a new post (simulated). Returns the created post dict."""
        response = self.post("/posts", json={"userId": user_id, "title": title, "body": body})
        return response.json()

    def search_posts(self, query: str) -> list:
        """
        Client-side filter: fetch all posts and return those whose title
        contains `query` (case-insensitive).
        """
        response = self.get("/posts") # querying happens client-side, not server-side
        posts = response.json()
        return[p for p in posts if query in p["title"]]


if __name__ == "__main__":
    client = JSONPlaceholderClient()

    # Get user 5's profile and print name, email, city
    print("1. User 5 profile:")
    user = client.get_user(5)
    print(f"   Name:  {user['name']}")
    print(f"   Email: {user['email']}")
    print(f"   City:  {user['address']['city']}")

    # Get user 5's posts and print count + first title
    print("\n2. User 5's posts:")
    posts = client.get_user_posts(5)
    print(f"   Count:       {len(posts)}")
    print(f"   First title: '{posts[0]['title']}'")

    
    # Create a post and print its id and title
    print("\n3. Create a new post:")
    post = client.create_post(
        user_id=5,
        title="demo title",
        body="demo body",
    )
    print(f"   ID:    {post['id']}")
    print(f"   Title: '{post['title']}'")

    # Search posts for keyword "qui" and print count + first 3 titles
    print("\n4. Search posts for 'qui':")
    results = client.search_posts("qui")
    print(f"   Matches: {len(results)}")
    for r in results[:3]:
        print(f"   - {r['title']}")