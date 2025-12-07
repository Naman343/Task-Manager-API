"""
Example script demonstrating Task Manager API usage
"""
import requests
import json

BASE_URL = "http://localhost:5000/api"

def print_response(response):
    """Pretty print response"""
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")

# 1. Register a new user
print("=== REGISTERING USER ===")
register_response = requests.post(
    f"{BASE_URL}/auth/register",
    json={"username": "demo_user", "password": "demo_pass123"}
)
print_response(register_response)

# 2. Login
print("=== LOGGING IN ===")
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    json={"username": "demo_user", "password": "demo_pass123"}
)
login_data = login_response.json()
print_response(login_response)

# Save access token
access_token = login_data.get('access_token')
headers = {"Authorization": f"Bearer {access_token}"}

# 3. Create tasks
print("=== CREATING TASKS ===")
for i in range(3):
    task_response = requests.post(
        f"{BASE_URL}/tasks",
        json={
            "title": f"Task {i+1}",
            "description": f"Description for task {i+1}",
            "completed": i == 0  # First task is completed
        },
        headers=headers
    )
    print_response(task_response)

# 4. Get all tasks
print("=== GETTING ALL TASKS ===")
tasks_response = requests.get(f"{BASE_URL}/tasks", headers=headers)
print_response(tasks_response)

# 5. Filter completed tasks
print("=== FILTERING COMPLETED TASKS ===")
completed_response = requests.get(
    f"{BASE_URL}/tasks?completed=true",
    headers=headers
)
print_response(completed_response)

# 6. Update a task
print("=== UPDATING TASK 2 ===")
update_response = requests.put(
    f"{BASE_URL}/tasks/2",
    json={"title": "Updated Task 2", "completed": True},
    headers=headers
)
print_response(update_response)

# 7. Get specific task
print("=== GETTING TASK 2 ===")
get_task_response = requests.get(f"{BASE_URL}/tasks/2", headers=headers)
print_response(get_task_response)

# 8. Delete a task
print("=== DELETING TASK 3 ===")
delete_response = requests.delete(f"{BASE_URL}/tasks/3", headers=headers)
print_response(delete_response)

# 9. Verify deletion
print("=== VERIFYING REMAINING TASKS ===")
final_tasks_response = requests.get(f"{BASE_URL}/tasks", headers=headers)
print_response(final_tasks_response)

print("✓ API demonstration complete!")
