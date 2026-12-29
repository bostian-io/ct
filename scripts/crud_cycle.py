import requests
import json

# --- post new todo ---
new_todo = {
    "title": "Complete Module 4",
    "completed": False,
    "userId": 1
}

response = requests.post(
    "https://jsonplaceholder.typicode.com/todos", json=new_todo
)

print("POST /todos")
print(f"Status: {response.status_code}")
created = response.json()
todo_id = created['id']
print(f"Added todo: Title - {created['title']}, ID - {todo_id}\n")

# --- get the todo we just created ---
response = requests.get(
    f"https://jsonplaceholder.typicode.com/todos/{todo_id}"
)

print(f"GET /todos/{todo_id}")
print(f"Status: {response.status_code}")
if response.ok: # true when below 400
    read = response.json()
    print(f"Retrieved todo: Todo ID - {read['id']}, Title - {read['title']}, Completed?: {read['completed']}\n")
else:
    print("Todo not found (jsonplaceholder didn't actually save it)\n")

# --- mark the todo completed ---
partial_update = {
    "completed": True
}

response = requests.patch(
    f"https://jsonplaceholder.typicode.com/todos/{todo_id}", json=partial_update
)

print(f"PATCH /todos/{todo_id}")
print(f"Status: {response.status_code}")
if response.ok:
    patched = response.json()
    print(f"Patched todo: Todo ID - {todo_id}, Title - {patched.get('title')}, Completed?: {patched.get('completed')}\n")
else:
    print("Update failed (there is no saved todo to update)\n")

# --- get the todo again to confirm update ---
# can't get update to appear because changes don't persist on jsonplaceholder 
response = requests.get(
    f"https://jsonplaceholder.typicode.com/todos/{todo_id}"
)

print(f"GET /todos/{todo_id}")
print(f"Status: {response.status_code}")
if response.ok:
    read_again = response.json()
    print(f"Retrieved todo: Todo ID - {todo_id}, Title - {read_again['title']}, Completed?: {read_again['completed']}\n")
else:
    print("Todo not found, so the update can't be verified\n")

# --- delete the todo ---
response = requests.delete(
    f"https://jsonplaceholder.typicode.com/todos/{todo_id}"
)

print(f"DELETE /todos/{todo_id}")
print(f"Status: {response.status_code}")
print("Delete accepted" if response.ok else "Delete failed")

# --- try to get again after deletion ---
response = requests.get(
    f"https://jsonplaceholder.typicode.com/todos/{todo_id}"
)

print(f"\nGET /todos/{todo_id}")
print(f"Status: {response.status_code}")
if response.status_code == 404:
    print("Todo not found")
else:
    print(response.json())