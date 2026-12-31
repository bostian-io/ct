import requests
import datetime

response = requests.get(
    "https://api.github.com/search/repositories",
    params={
        "q": "org:google",
        "sort": "stars",
        "per_page": 3,
        "order": "desc"
    },
    headers={"Accept": "application/vnd.github.v3+json"}
)

repos = response.json()["items"]
print(f"Showing Google's {len(repos)} most starred repos:\n")
for repo in repos:
    print(f"    repo: {repo['name']}")
    print(f"    description: {repo['description']}")
    print(f"    Language: {repo.get('language', 'Not specified')}")
    print(f"    Stars: {repo['stargazers_count']}")
    print(f"    Updated: {repo['updated_at'][:10]}")
    print()

# Convert the reset timestamp to a readable time
reset_timestamp = response.headers.get('X-RateLimit-Reset')
if reset_timestamp:
    reset_time = datetime.datetime.fromtimestamp(int(reset_timestamp))
    print(f"Resets at:  {reset_time.strftime('%H:%M:%S')}")