from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy import or_, and_
import os

app = Flask(__name__)

# Configuration
# PostgreSQL Configuration
# Format: postgresql://username:password@host:port/database_name
# Default uses environment variable or falls back to local PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL',
    'postgresql://snippet_user:snippet_pass@localhost:5432/code_snippets_db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

db = SQLAlchemy(app)
jwt = JWTManager(app)

# Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    snippets = db.relationship('Snippet', backref='author', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class Snippet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    code = db.Column(db.Text, nullable=False)
    language = db.Column(db.String(50), nullable=False)
    framework = db.Column(db.String(50))
    tags = db.Column(db.String(200))
    is_private = db.Column(db.Boolean, default=False)
    version = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    ratings = db.relationship('Rating', backref='snippet', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='snippet', lazy=True, cascade='all, delete-orphan')
    versions = db.relationship('SnippetVersion', backref='snippet', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_code=True):
        avg_rating = db.session.query(db.func.avg(Rating.score)).filter(Rating.snippet_id == self.id).scalar()
        
        snippet_dict = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'language': self.language,
            'framework': self.framework,
            'tags': self.tags.split(',') if self.tags else [],
            'is_private': self.is_private,
            'version': self.version,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'author': self.author.username,
            'author_id': self.user_id,
            'rating': round(avg_rating, 2) if avg_rating else None,
            'total_ratings': len(self.ratings),
            'total_comments': len(self.comments)
        }
        
        if include_code:
            snippet_dict['code'] = self.code
            
        return snippet_dict


class SnippetVersion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    snippet_id = db.Column(db.Integer, db.ForeignKey('snippet.id'), nullable=False)
    version_number = db.Column(db.Integer, nullable=False)
    code = db.Column(db.Text, nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'version_number': self.version_number,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }


class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    score = db.Column(db.Integer, nullable=False)
    snippet_id = db.Column(db.Integer, db.ForeignKey('snippet.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('snippet_id', 'user_id', name='_snippet_user_uc'),)


class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    snippet_id = db.Column(db.Integer, db.ForeignKey('snippet.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    author = db.relationship('User', backref='comments')

    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'author': self.author.username,
            'created_at': self.created_at.isoformat()
        }


def get_current_user():
    user_id = get_jwt_identity()
    return User.query.get(user_id)


@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(username=data['username'], email=data['email'])
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict(),
        'access_token': access_token
    }), 201


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': 'Missing username or password'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    access_token = create_access_token(identity=user.id)
    
    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'access_token': access_token
    }), 200


@app.route('/api/auth/me', methods=['GET'])
@jwt_required()
def get_current_user_info():
    user = get_current_user()
    return jsonify(user.to_dict()), 200


@app.route('/api/snippets', methods=['GET'])
def get_snippets():
    language = request.args.get('language')
    framework = request.args.get('framework')
    tags = request.args.get('tags')
    search = request.args.get('search')
    author = request.args.get('author')
    sort_by = request.args.get('sort_by', 'created_at')
    order = request.args.get('order', 'desc')
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    
    query = Snippet.query.filter_by(is_private=False)
    
    if language:
        query = query.filter(Snippet.language == language)
    
    if framework:
        query = query.filter(Snippet.framework == framework)
    
    if tags:
        tag_list = tags.split(',')
        for tag in tag_list:
            query = query.filter(Snippet.tags.contains(tag.strip()))
    
    if search:
        query = query.filter(
            or_(
                Snippet.title.contains(search),
                Snippet.description.contains(search),
                Snippet.code.contains(search)
            )
        )
    
    if author:
        user = User.query.filter_by(username=author).first()
        if user:
            query = query.filter(Snippet.user_id == user.id)
    
    if sort_by == 'rating':
        query = query.outerjoin(Rating).group_by(Snippet.id).order_by(
            db.func.avg(Rating.score).desc() if order == 'desc' else db.func.avg(Rating.score).asc()
        )
    else:
        sort_column = getattr(Snippet, sort_by, Snippet.created_at)
        query = query.order_by(sort_column.desc() if order == 'desc' else sort_column.asc())
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'snippets': [snippet.to_dict(include_code=False) for snippet in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page,
        'per_page': per_page
    }), 200


@app.route('/api/snippets/<int:snippet_id>', methods=['GET'])
def get_snippet(snippet_id):
    snippet = Snippet.query.get_or_404(snippet_id)
    
    if snippet.is_private:
        try:
            user = get_current_user()
            if snippet.user_id != user.id:
                return jsonify({'error': 'Access denied'}), 403
        except:
            return jsonify({'error': 'Access denied'}), 403
    
    return jsonify(snippet.to_dict()), 200


@app.route('/api/snippets', methods=['POST'])
@jwt_required()
def create_snippet():
    user = get_current_user()
    data = request.get_json()
    
    if not data or not data.get('title') or not data.get('code') or not data.get('language'):
        return jsonify({'error': 'Missing required fields'}), 400
    
    snippet = Snippet(
        title=data['title'],
        description=data.get('description', ''),
        code=data['code'],
        language=data['language'],
        framework=data.get('framework'),
        tags=','.join(data.get('tags', [])) if isinstance(data.get('tags'), list) else data.get('tags', ''),
        is_private=data.get('is_private', False),
        user_id=user.id
    )
    
    db.session.add(snippet)
    db.session.commit()
    
    version = SnippetVersion(
        snippet_id=snippet.id,
        version_number=1,
        code=snippet.code,
        description='Initial version'
    )
    db.session.add(version)
    db.session.commit()
    
    return jsonify({
        'message': 'Snippet created successfully',
        'snippet': snippet.to_dict()
    }), 201


@app.route('/api/snippets/<int:snippet_id>', methods=['PUT'])
@jwt_required()
def update_snippet(snippet_id):
    user = get_current_user()
    snippet = Snippet.query.get_or_404(snippet_id)
    
    if snippet.user_id != user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    code_changed = data.get('code') and data['code'] != snippet.code
    
    if data.get('title'):
        snippet.title = data['title']
    if data.get('description') is not None:
        snippet.description = data['description']
    if data.get('code'):
        snippet.code = data['code']
    if data.get('language'):
        snippet.language = data['language']
    if data.get('framework') is not None:
        snippet.framework = data['framework']
    if data.get('tags') is not None:
        snippet.tags = ','.join(data['tags']) if isinstance(data['tags'], list) else data['tags']
    if data.get('is_private') is not None:
        snippet.is_private = data['is_private']
    
    if code_changed:
        snippet.version += 1
        version = SnippetVersion(
            snippet_id=snippet.id,
            version_number=snippet.version,
            code=snippet.code,
            description=data.get('version_description', f'Version {snippet.version}')
        )
        db.session.add(version)
    
    snippet.updated_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'message': 'Snippet updated successfully',
        'snippet': snippet.to_dict()
    }), 200


@app.route('/api/snippets/<int:snippet_id>', methods=['DELETE'])
@jwt_required()
def delete_snippet(snippet_id):
    user = get_current_user()
    snippet = Snippet.query.get_or_404(snippet_id)
    
    if snippet.user_id != user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(snippet)
    db.session.commit()
    
    return jsonify({'message': 'Snippet deleted successfully'}), 200


@app.route('/api/snippets/<int:snippet_id>/versions', methods=['GET'])
def get_snippet_versions(snippet_id):
    snippet = Snippet.query.get_or_404(snippet_id)
    
    if snippet.is_private:
        try:
            user = get_current_user()
            if snippet.user_id != user.id:
                return jsonify({'error': 'Access denied'}), 403
        except:
            return jsonify({'error': 'Access denied'}), 403
    
    versions = SnippetVersion.query.filter_by(snippet_id=snippet_id).order_by(
        SnippetVersion.version_number.desc()
    ).all()
    
    return jsonify({
        'versions': [v.to_dict() for v in versions]
    }), 200


@app.route('/api/snippets/<int:snippet_id>/versions/<int:version_number>', methods=['GET'])
def get_snippet_version(snippet_id, version_number):
    snippet = Snippet.query.get_or_404(snippet_id)
    
    if snippet.is_private:
        try:
            user = get_current_user()
            if snippet.user_id != user.id:
                return jsonify({'error': 'Access denied'}), 403
        except:
            return jsonify({'error': 'Access denied'}), 403
    
    version = SnippetVersion.query.filter_by(
        snippet_id=snippet_id, 
        version_number=version_number
    ).first_or_404()
    
    return jsonify({
        'version': version.to_dict(),
        'code': version.code
    }), 200


@app.route('/api/snippets/<int:snippet_id>/ratings', methods=['POST'])
@jwt_required()
def rate_snippet(snippet_id):
    user = get_current_user()
    snippet = Snippet.query.get_or_404(snippet_id)
    data = request.get_json()
    
    if not data or 'score' not in data:
        return jsonify({'error': 'Missing score'}), 400
    
    score = data['score']
    if score < 1 or score > 5:
        return jsonify({'error': 'Score must be between 1 and 5'}), 400
    
    existing_rating = Rating.query.filter_by(snippet_id=snippet_id, user_id=user.id).first()
    
    if existing_rating:
        existing_rating.score = score
        message = 'Rating updated successfully'
    else:
        rating = Rating(snippet_id=snippet_id, user_id=user.id, score=score)
        db.session.add(rating)
        message = 'Rating added successfully'
    
    db.session.commit()
    
    avg_rating = db.session.query(db.func.avg(Rating.score)).filter(
        Rating.snippet_id == snippet_id
    ).scalar()
    
    return jsonify({
        'message': message,
        'average_rating': round(avg_rating, 2) if avg_rating else None
    }), 200


@app.route('/api/snippets/<int:snippet_id>/comments', methods=['GET'])
def get_comments(snippet_id):
    snippet = Snippet.query.get_or_404(snippet_id)
    
    if snippet.is_private:
        try:
            user = get_current_user()
            if snippet.user_id != user.id:
                return jsonify({'error': 'Access denied'}), 403
        except:
            return jsonify({'error': 'Access denied'}), 403
    
    comments = Comment.query.filter_by(snippet_id=snippet_id).order_by(
        Comment.created_at.desc()
    ).all()
    
    return jsonify({
        'comments': [comment.to_dict() for comment in comments]
    }), 200


@app.route('/api/snippets/<int:snippet_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(snippet_id):
    user = get_current_user()
    snippet = Snippet.query.get_or_404(snippet_id)
    data = request.get_json()
    
    if not data or not data.get('content'):
        return jsonify({'error': 'Missing content'}), 400
    
    comment = Comment(
        content=data['content'],
        snippet_id=snippet_id,
        user_id=user.id
    )
    
    db.session.add(comment)
    db.session.commit()
    
    return jsonify({
        'message': 'Comment added successfully',
        'comment': comment.to_dict()
    }), 201


@app.route('/api/snippets/<int:snippet_id>/comments/<int:comment_id>', methods=['DELETE'])
@jwt_required()
def delete_comment(snippet_id, comment_id):
    user = get_current_user()
    comment = Comment.query.get_or_404(comment_id)
    
    if comment.snippet_id != snippet_id:
        return jsonify({'error': 'Comment not found'}), 404
    
    if comment.user_id != user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(comment)
    db.session.commit()
    
    return jsonify({'message': 'Comment deleted successfully'}), 200


@app.route('/api/stats', methods=['GET'])
def get_stats():
    total_snippets = Snippet.query.filter_by(is_private=False).count()
    total_users = User.query.count()
    languages = db.session.query(
        Snippet.language, 
        db.func.count(Snippet.id)
    ).filter_by(is_private=False).group_by(Snippet.language).all()
    
    top_rated = Snippet.query.filter_by(is_private=False).outerjoin(Rating).group_by(
        Snippet.id
    ).order_by(db.func.avg(Rating.score).desc()).limit(5).all()
    
    return jsonify({
        'total_snippets': total_snippets,
        'total_users': total_users,
        'languages': [{'language': lang, 'count': count} for lang, count in languages],
        'top_rated_snippets': [snippet.to_dict(include_code=False) for snippet in top_rated]
    }), 200


@app.route('/api/my-snippets', methods=['GET'])
@jwt_required()
def get_my_snippets():
    user = get_current_user()
    snippets = Snippet.query.filter_by(user_id=user.id).order_by(
        Snippet.updated_at.desc()
    ).all()
    
    return jsonify({
        'snippets': [snippet.to_dict(include_code=False) for snippet in snippets]
    }), 200


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat()
    }), 200


@app.before_request
def create_tables():
    if not hasattr(app, 'tables_created'):
        db.create_all()
        app.tables_created = True


if __name__ == '__main__':
    app.run(debug=True, port=5000)
