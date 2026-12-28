import requests

# --- GET ----
# --- GET all users and print each user's name and email ----
response = requests.get("https://jsonplaceholder.typicode.com/users")

users = response.json()
print("\n=== users ===")
print(f"Status Code: {response.status_code}\n")  # 200 = success
for user in users:
    print(f"User: {user['name']}, e-mail: {user['email']}")

# --- GET all posts by user #3 ---
user_id = 3
response = requests.get("https://jsonplaceholder.typicode.com/posts", params={"userId": user_id})

posts = response.json()
print("\n=== posts by user ID ===")
print(f"Status Code: {response.status_code}\n")  # 200 = success
print(f"User {user_id} has {len(posts)} posts: ")
for post in posts[:30]:
    print(f"post id:[{post['id']}] post title:{post['title'][:50]}...")

# --- GET all comments on post #1 ---
response = requests.get("https://jsonplaceholder.typicode.com/posts/1/comments")

comments = response.json()
print("\n=== comments by post ===")
print(f"Status Code: {response.status_code}\n")  # 200 = success
for comment in comments:
    print(f"comment id: {comment['id']}, comment: {comment['body']}\n")

# --- POST ---
# --- POST a new post (simulated) and print the response ---
new_post = {
    "title": "My First API Post",
    "body": "This was created by sending a POST request!",
    "userId": 1,
}

response = requests.post(
    "https://jsonplaceholder.typicode.com/posts",
    json=new_post
)

print("=== post ===")
print(f"Create Status: {response.status_code}\n")  # 201 = Created
created = response.json()
print(f"Created post with id: {created['id']}")
print(f"Title: {created['title']}")