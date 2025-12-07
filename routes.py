from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token, create_refresh_token,
    jwt_required, get_jwt_identity, get_jwt
)
from models import db, User, Task
from flasgger import swag_from

auth_bp = Blueprint('auth', __name__)
tasks_bp = Blueprint('tasks', __name__)


# ============== AUTHENTICATION ENDPOINTS ==============

@auth_bp.route('/register', methods=['POST'])
def register():
    """
    Register a new user
    ---
    tags:
      - Authentication
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: johndoe
            password:
              type: string
              example: securepassword123
            role:
              type: string
              example: user
              description: Optional - defaults to 'user', can be 'admin'
    responses:
      201:
        description: User created successfully
        schema:
          type: object
          properties:
            message:
              type: string
              example: User created successfully
            user:
              type: object
              properties:
                id:
                  type: integer
                username:
                  type: string
                role:
                  type: string
      400:
        description: Bad request - missing fields or user exists
    """
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password are required'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    user = User(username=data['username'], role=data.get('role', 'user'))
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({
        'message': 'User created successfully',
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Login and receive JWT tokens
    ---
    tags:
      - Authentication
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - username
            - password
          properties:
            username:
              type: string
              example: johndoe
            password:
              type: string
              example: securepassword123
    responses:
      200:
        description: Login successful
        schema:
          type: object
          properties:
            access_token:
              type: string
            refresh_token:
              type: string
            user:
              type: object
      401:
        description: Invalid credentials
    """
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Username and password are required'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid username or password'}), 401
    
    access_token = create_access_token(identity=str(user.id), additional_claims={'role': user.role})
    refresh_token = create_refresh_token(identity=str(user.id))
    
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    }), 200


# ============== TASK CRUD ENDPOINTS ==============

@tasks_bp.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    """
    Get all tasks for the authenticated user with pagination and filtering
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: Authorization
        in: header
        type: string
        required: true
        description: JWT token in format 'Bearer {token}'
      - name: page
        in: query
        type: integer
        default: 1
        description: Page number for pagination
      - name: per_page
        in: query
        type: integer
        default: 10
        description: Items per page (max 100)
      - name: completed
        in: query
        type: boolean
        description: Filter by completion status (true/false)
    responses:
      200:
        description: List of tasks
        schema:
          type: object
          properties:
            tasks:
              type: array
              items:
                type: object
            page:
              type: integer
            per_page:
              type: integer
            total:
              type: integer
            pages:
              type: integer
    """
    user_id = int(get_jwt_identity())
    user_role = get_jwt().get('role')
    
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    
    # Start query
    if user_role == 'admin':
        query = Task.query
    else:
        query = Task.query.filter_by(user_id=user_id)
    
    # Filter by completion status if provided
    completed = request.args.get('completed')
    if completed is not None:
        completed_bool = completed.lower() in ['true', '1', 'yes']
        query = query.filter_by(completed=completed_bool)
    
    # Paginate results
    pagination = query.order_by(Task.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'tasks': [task.to_dict() for task in pagination.items],
        'page': page,
        'per_page': per_page,
        'total': pagination.total,
        'pages': pagination.pages
    }), 200


@tasks_bp.route('/tasks/<int:task_id>', methods=['GET'])
@jwt_required()
def get_task(task_id):
    """
    Get a specific task by ID
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: Authorization
        in: header
        type: string
        required: true
        description: JWT token in format 'Bearer {token}'
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task details
        schema:
          type: object
      404:
        description: Task not found
      403:
        description: Forbidden - not your task
    """
    user_id = int(get_jwt_identity())
    user_role = get_jwt().get('role')
    
    task = Task.query.get_or_404(task_id)
    
    # Check permission
    if user_role != 'admin' and task.user_id != user_id:
        return jsonify({'error': 'Forbidden - you can only view your own tasks'}), 403
    
    return jsonify(task.to_dict()), 200


@tasks_bp.route('/tasks', methods=['POST'])
@jwt_required()
def create_task():
    """
    Create a new task
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: Authorization
        in: header
        type: string
        required: true
        description: JWT token in format 'Bearer {token}'
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
          properties:
            title:
              type: string
              example: Complete project documentation
            description:
              type: string
              example: Write comprehensive API documentation with examples
            completed:
              type: boolean
              default: false
    responses:
      201:
        description: Task created successfully
        schema:
          type: object
      400:
        description: Bad request - missing title
    """
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('title'):
        return jsonify({'error': 'Title is required'}), 400
    
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        completed=data.get('completed', False),
        user_id=user_id
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify(task.to_dict()), 201


@tasks_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """
    Update an existing task
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: Authorization
        in: header
        type: string
        required: true
        description: JWT token in format 'Bearer {token}'
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            description:
              type: string
            completed:
              type: boolean
    responses:
      200:
        description: Task updated successfully
        schema:
          type: object
      404:
        description: Task not found
      403:
        description: Forbidden - not your task
    """
    user_id = int(get_jwt_identity())
    user_role = get_jwt().get('role')
    
    task = Task.query.get_or_404(task_id)
    
    # Check permission
    if user_role != 'admin' and task.user_id != user_id:
        return jsonify({'error': 'Forbidden - you can only update your own tasks'}), 403
    
    data = request.get_json()
    
    if 'title' in data:
        task.title = data['title']
    if 'description' in data:
        task.description = data['description']
    if 'completed' in data:
        task.completed = data['completed']
    
    task.updated_at = db.func.now()
    db.session.commit()
    
    return jsonify(task.to_dict()), 200


@tasks_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """
    Delete a task
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: Authorization
        in: header
        type: string
        required: true
        description: JWT token in format 'Bearer {token}'
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task deleted successfully
      404:
        description: Task not found
      403:
        description: Forbidden - not your task
    """
    user_id = int(get_jwt_identity())
    user_role = get_jwt().get('role')
    
    task = Task.query.get_or_404(task_id)
    
    # Check permission
    if user_role != 'admin' and task.user_id != user_id:
        return jsonify({'error': 'Forbidden - you can only delete your own tasks'}), 403
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'message': 'Task deleted successfully'}), 200
