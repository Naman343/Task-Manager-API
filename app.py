from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flasgger import Swagger
from config import Config
from models import db

jwt = JWTManager()
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    Swagger(app)
    
    from routes import auth_bp, tasks_bp
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(tasks_bp, url_prefix='/api')
    
    # Root route - API information
    @app.route('/')
    def index():
        return jsonify({
            'message': 'Welcome to Task Manager API',
            'version': '1.0.0',
            'documentation': '/apidocs',
            'endpoints': {
                'auth': {
                    'register': 'POST /api/auth/register',
                    'login': 'POST /api/auth/login'
                },
                'tasks': {
                    'list': 'GET /api/tasks',
                    'create': 'POST /api/tasks',
                    'get': 'GET /api/tasks/{id}',
                    'update': 'PUT /api/tasks/{id}',
                    'delete': 'DELETE /api/tasks/{id}'
                }
            },
            'status': 'running'
        })
    
    with app.app_context():
        db.create_all()
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
