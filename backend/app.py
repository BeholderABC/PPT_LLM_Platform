from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import io
import base64
from dotenv import load_dotenv
import pymysql

# Install PyMySQL as MySQLdb
pymysql.install_as_MySQLdb()

# Load environment variables
load_dotenv()

# Import existing core functionality
from core.input_processor import InputProcessor
from core.outline_generator import OutlineGenerator
from core.output_generator import OutputGenerator
from core.ppt_generator import generate_pptx_from_outline
from schemas.outline import Outline, Section, Slide
from llm.factory import LLMFactory
from config import Config

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql://root:password@localhost/ppt_llm_platform')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'your-jwt-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
CORS(app)
db = SQLAlchemy(app)
jwt = JWTManager(app)

# JWT配置 - 确保用户ID是字符串格式
@jwt.user_identity_loader
def user_identity_lookup(user):
    return str(user)

@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    identity = jwt_data["sub"]
    return User.query.filter_by(id=int(identity)).first()

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    projects = db.relationship('Project', backref='user', lazy=True)

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    content = db.Column(db.Text)
    outline_data = db.Column(db.JSON)
    status = db.Column(db.String(20), default='draft')
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

# Initialize core components
llm_factory = LLMFactory()
llm = llm_factory.create()
outline_generator = OutlineGenerator(llm)
output_generator = OutputGenerator()
input_processor = InputProcessor()

# Authentication Routes
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            password_hash=generate_password_hash(data['password'])
        )
        db.session.add(user)
        db.session.commit()
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'User created successfully',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data.get('username') or not data.get('password'):
            return jsonify({'error': 'Missing username or password'}), 400
        
        # Find user by username
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not check_password_hash(user.password_hash, data['password']):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Create access token
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Project Routes
@app.route('/api/projects', methods=['GET'])
@jwt_required()
def get_projects():
    try:
        user_id = get_jwt_identity()
        projects = Project.query.filter_by(user_id=user_id).all()
        
        projects_data = []
        for project in projects:
            projects_data.append({
                'id': project.id,
                'title': project.title,
                'description': project.description,
                'status': project.status,
                'created_at': project.created_at.isoformat(),
                'updated_at': project.updated_at.isoformat(),
                'slide_count': len(project.outline_data.get('sections', [])) if project.outline_data else 0
            })
        
        return jsonify({'projects': projects_data}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects', methods=['POST'])
@jwt_required()
def create_project():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('title'):
            return jsonify({'error': 'Title is required'}), 400
        
        project = Project(
            title=data['title'],
            description=data.get('description', ''),
            content=data.get('content', ''),
            outline_data=data.get('outline_data'),
            status=data.get('status', 'draft'),
            user_id=user_id
        )
        
        db.session.add(project)
        db.session.commit()
        
        return jsonify({
            'message': 'Project created successfully',
            'project': {
                'id': project.id,
                'title': project.title,
                'description': project.description,
                'status': project.status,
                'created_at': project.created_at.isoformat(),
                'updated_at': project.updated_at.isoformat()
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<int:project_id>', methods=['GET'])
@jwt_required()
def get_project(project_id):
    try:
        user_id = get_jwt_identity()
        project = Project.query.filter_by(id=project_id, user_id=user_id).first()
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        return jsonify({
            'project': {
                'id': project.id,
                'title': project.title,
                'description': project.description,
                'content': project.content,
                'outline_data': project.outline_data,
                'status': project.status,
                'created_at': project.created_at.isoformat(),
                'updated_at': project.updated_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<int:project_id>', methods=['PUT'])
@jwt_required()
def update_project(project_id):
    try:
        user_id = get_jwt_identity()
        project = Project.query.filter_by(id=project_id, user_id=user_id).first()
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        data = request.get_json()
        
        if 'title' in data:
            project.title = data['title']
        if 'description' in data:
            project.description = data['description']
        if 'content' in data:
            project.content = data['content']
        if 'outline_data' in data:
            project.outline_data = data['outline_data']
        if 'status' in data:
            project.status = data['status']
        
        project.updated_at = datetime.now()
        db.session.commit()
        
        return jsonify({'message': 'Project updated successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
@jwt_required()
def delete_project(project_id):
    try:
        user_id = get_jwt_identity()
        project = Project.query.filter_by(id=project_id, user_id=user_id).first()
        
        if not project:
            return jsonify({'error': 'Project not found'}), 404
        
        db.session.delete(project)
        db.session.commit()
        
        return jsonify({'message': 'Project deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# AI Generation Route
@app.route('/api/generate-outline', methods=['POST'])
@jwt_required()
def generate_outline():
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data.get('content'):
            return jsonify({'error': 'Content is required'}), 400
        
        # Process input
        content = data['content']
        style = data.get('style', 'business')
        page_range = data.get('page_range', [10, 20])
        
        # Generate outline using existing functionality
        outline = outline_generator.generate_outline(content)
        
        # Convert to JSON format
        outline_data = {
            'title': outline.title,
            'sections': []
        }
        
        for section in outline.sections:
            section_data = {
                'title': section.title,
                'slides': []
            }
            for slide in section.slides:
                slide_data = {
                    'title': slide.title,
                    'content': slide.content
                }
                section_data['slides'].append(slide_data)
            outline_data['sections'].append(section_data)
        
        return jsonify({
            'outline': outline_data,
            'style': style,
            'page_range': page_range
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# File Upload Route
@app.route('/api/upload-file', methods=['POST'])
@jwt_required()
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save file temporarily
        upload_folder = 'uploads'
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        
        filename = f"{datetime.now().timestamp()}_{file.filename}"
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # Process file using existing input processor
        try:
            content = input_processor.process(filepath)
            
            # Clean up temporary file
            os.remove(filepath)
            
            return jsonify({
                'content': content,
                'filename': file.filename
            }), 200
            
        except Exception as e:
            # Clean up temporary file on error
            if os.path.exists(filepath):
                os.remove(filepath)
            raise e
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# PPT Generation Route
@app.route('/api/generate-pptx', methods=['POST'])
@jwt_required()
def generate_pptx():
    """Generate a PPTX file from outline data with optional AI images.
    Returns binary .pptx file directly (not base64 JSON) to handle large files.
    """
    try:
        user_id = get_jwt_identity()
        data = request.get_json()

        if not data.get('outline'):
            return jsonify({'error': 'Outline data is required'}), 400

        outline_data = data['outline']
        theme = data.get('theme', 'business')
        include_images = data.get('include_images', False)
        image_provider = data.get('image_provider', 'nanobanana')

        # Construct Outline object from JSON
        try:
            sections = []
            for sec in outline_data.get('sections', []):
                slides = []
                for sld in sec.get('slides', []):
                    slides.append(Slide(
                        title=sld.get('title', ''),
                        content=sld.get('content', [])
                    ))
                sections.append(Section(
                    title=sec.get('title', ''),
                    slides=slides
                ))
            outline = Outline(
                title=outline_data.get('title', 'Untitled'),
                sections=sections
            )
        except Exception as e:
            return jsonify({'error': f'Invalid outline format: {str(e)}'}), 400

        # Generate PPTX
        output_dir = Config.PPT_OUTPUT_DIR
        output_dir.mkdir(parents=True, exist_ok=True)

        safe_title = "".join(c if c.isalnum() or c in (' ', '_', '-') else '_'
                             for c in outline.title[:40])
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{safe_title}.pptx"
        output_path = output_dir / filename

        pptx_bytes = generate_pptx_from_outline(
            outline=outline,
            theme=theme,
            include_images=include_images,
            image_provider=image_provider,
            output_path=str(output_path)
        )

        slide_count = sum(len(section.slides) for section in outline.sections)

        # Return binary file directly – avoids base64 memory issues with large PPTX
        from flask import send_file
        response = send_file(
            io.BytesIO(pptx_bytes),
            mimetype='application/vnd.openxmlformats-officedocument.presentationml.presentation',
            as_attachment=True,
            download_name=filename
        )
        response.headers['X-Slide-Count'] = str(slide_count)
        response.headers['X-File-Size'] = str(len(pptx_bytes))
        response.headers['X-Include-Images'] = str(include_images).lower()
        response.headers['X-Theme'] = theme
        return response

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

# Health Check
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()}), 200

# Create tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)