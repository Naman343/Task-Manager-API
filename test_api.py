import pytest
from app import create_app, db
from models import User, Task

@pytest.fixture
def app():
    """Create and configure a test app instance"""
    app = create_app()
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'JWT_SECRET_KEY': 'test-secret-key'
    })
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    """Test client for making requests"""
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    """Create a user and return authorization headers"""
    # Register user
    client.post('/api/auth/register', json={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    # Login
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpass123'
    })
    
    token = response.get_json()['access_token']
    return {'Authorization': f'Bearer {token}'}

@pytest.fixture
def admin_headers(client):
    """Create an admin user and return authorization headers"""
    # Register admin
    client.post('/api/auth/register', json={
        'username': 'admin',
        'password': 'adminpass123',
        'role': 'admin'
    })
    
    # Login
    response = client.post('/api/auth/login', json={
        'username': 'admin',
        'password': 'adminpass123'
    })
    
    token = response.get_json()['access_token']
    return {'Authorization': f'Bearer {token}'}


# ============== AUTHENTICATION TESTS ==============

def test_register_user(client):
    """Test user registration"""
    response = client.post('/api/auth/register', json={
        'username': 'newuser',
        'password': 'password123'
    })
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['message'] == 'User created successfully'
    assert data['user']['username'] == 'newuser'
    assert data['user']['role'] == 'user'

def test_register_duplicate_user(client):
    """Test registering duplicate username"""
    client.post('/api/auth/register', json={
        'username': 'duplicate',
        'password': 'password123'
    })
    
    response = client.post('/api/auth/register', json={
        'username': 'duplicate',
        'password': 'password456'
    })
    
    assert response.status_code == 400
    assert 'already exists' in response.get_json()['error']

def test_register_missing_fields(client):
    """Test registration with missing fields"""
    response = client.post('/api/auth/register', json={
        'username': 'testuser'
    })
    
    assert response.status_code == 400

def test_login_success(client):
    """Test successful login"""
    client.post('/api/auth/register', json={
        'username': 'loginuser',
        'password': 'password123'
    })
    
    response = client.post('/api/auth/login', json={
        'username': 'loginuser',
        'password': 'password123'
    })
    
    assert response.status_code == 200
    data = response.get_json()
    assert 'access_token' in data
    assert 'refresh_token' in data
    assert data['user']['username'] == 'loginuser'

def test_login_invalid_credentials(client):
    """Test login with invalid credentials"""
    client.post('/api/auth/register', json={
        'username': 'user',
        'password': 'correctpass'
    })
    
    response = client.post('/api/auth/login', json={
        'username': 'user',
        'password': 'wrongpass'
    })
    
    assert response.status_code == 401


# ============== TASK CRUD TESTS ==============

def test_create_task(client, auth_headers):
    """Test creating a new task"""
    response = client.post('/api/tasks', 
        json={
            'title': 'Test Task',
            'description': 'Test Description'
        },
        headers=auth_headers
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == 'Test Task'
    assert data['description'] == 'Test Description'
    assert data['completed'] == False

def test_create_task_without_auth(client):
    """Test creating task without authentication"""
    response = client.post('/api/tasks', json={
        'title': 'Test Task'
    })
    
    assert response.status_code == 401

def test_create_task_missing_title(client, auth_headers):
    """Test creating task without title"""
    response = client.post('/api/tasks',
        json={'description': 'No title'},
        headers=auth_headers
    )
    
    assert response.status_code == 400

def test_get_all_tasks(client, auth_headers):
    """Test retrieving all tasks"""
    # Create tasks
    client.post('/api/tasks', 
        json={'title': 'Task 1'},
        headers=auth_headers
    )
    client.post('/api/tasks',
        json={'title': 'Task 2'},
        headers=auth_headers
    )
    
    response = client.get('/api/tasks', headers=auth_headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['tasks']) == 2
    assert data['total'] == 2

def test_get_task_by_id(client, auth_headers):
    """Test retrieving a specific task"""
    # Create task
    create_response = client.post('/api/tasks',
        json={'title': 'Specific Task'},
        headers=auth_headers
    )
    task_id = create_response.get_json()['id']
    
    response = client.get(f'/api/tasks/{task_id}', headers=auth_headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == 'Specific Task'

def test_get_nonexistent_task(client, auth_headers):
    """Test retrieving a non-existent task"""
    response = client.get('/api/tasks/9999', headers=auth_headers)
    assert response.status_code == 404

def test_update_task(client, auth_headers):
    """Test updating a task"""
    # Create task
    create_response = client.post('/api/tasks',
        json={'title': 'Original Title'},
        headers=auth_headers
    )
    task_id = create_response.get_json()['id']
    
    # Update task
    response = client.put(f'/api/tasks/{task_id}',
        json={
            'title': 'Updated Title',
            'completed': True
        },
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == 'Updated Title'
    assert data['completed'] == True

def test_delete_task(client, auth_headers):
    """Test deleting a task"""
    # Create task
    create_response = client.post('/api/tasks',
        json={'title': 'To Delete'},
        headers=auth_headers
    )
    task_id = create_response.get_json()['id']
    
    # Delete task
    response = client.delete(f'/api/tasks/{task_id}', headers=auth_headers)
    
    assert response.status_code == 200
    assert 'deleted successfully' in response.get_json()['message']
    
    # Verify deletion
    get_response = client.get(f'/api/tasks/{task_id}', headers=auth_headers)
    assert get_response.status_code == 404


# ============== PAGINATION AND FILTERING TESTS ==============

def test_task_pagination(client, auth_headers):
    """Test task pagination"""
    # Create 15 tasks
    for i in range(15):
        client.post('/api/tasks',
            json={'title': f'Task {i}'},
            headers=auth_headers
        )
    
    # Get first page
    response = client.get('/api/tasks?page=1&per_page=10', headers=auth_headers)
    data = response.get_json()
    
    assert response.status_code == 200
    assert len(data['tasks']) == 10
    assert data['total'] == 15
    assert data['pages'] == 2
    
    # Get second page
    response = client.get('/api/tasks?page=2&per_page=10', headers=auth_headers)
    data = response.get_json()
    
    assert len(data['tasks']) == 5

def test_filter_by_completed(client, auth_headers):
    """Test filtering tasks by completion status"""
    # Create completed and incomplete tasks
    client.post('/api/tasks',
        json={'title': 'Incomplete', 'completed': False},
        headers=auth_headers
    )
    client.post('/api/tasks',
        json={'title': 'Complete', 'completed': True},
        headers=auth_headers
    )
    
    # Filter completed tasks
    response = client.get('/api/tasks?completed=true', headers=auth_headers)
    data = response.get_json()
    
    assert response.status_code == 200
    assert len(data['tasks']) == 1
    assert data['tasks'][0]['completed'] == True


# ============== USER ROLES TESTS ==============

def test_regular_user_cannot_access_other_tasks(client, auth_headers):
    """Test that regular users can only see their own tasks"""
    # Create another user
    client.post('/api/auth/register', json={
        'username': 'otheruser',
        'password': 'password123'
    })
    
    other_response = client.post('/api/auth/login', json={
        'username': 'otheruser',
        'password': 'password123'
    })
    other_token = other_response.get_json()['access_token']
    other_headers = {'Authorization': f'Bearer {other_token}'}
    
    # Create task as first user
    create_response = client.post('/api/tasks',
        json={'title': 'Private Task'},
        headers=auth_headers
    )
    task_id = create_response.get_json()['id']
    
    # Try to access as other user
    response = client.get(f'/api/tasks/{task_id}', headers=other_headers)
    assert response.status_code == 403

def test_admin_can_access_all_tasks(client, admin_headers, auth_headers):
    """Test that admin users can see all tasks"""
    # Create task as regular user
    client.post('/api/tasks',
        json={'title': 'User Task'},
        headers=auth_headers
    )
    
    # Admin gets all tasks
    response = client.get('/api/tasks', headers=admin_headers)
    data = response.get_json()
    
    assert response.status_code == 200
    # Should see tasks from all users
    assert data['total'] >= 1

def test_admin_can_delete_any_task(client, admin_headers, auth_headers):
    """Test that admin can delete any user's task"""
    # Create task as regular user
    create_response = client.post('/api/tasks',
        json={'title': 'User Task'},
        headers=auth_headers
    )
    task_id = create_response.get_json()['id']
    
    # Admin deletes it
    response = client.delete(f'/api/tasks/{task_id}', headers=admin_headers)
    assert response.status_code == 200
