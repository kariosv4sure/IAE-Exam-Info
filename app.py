from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_from_directory, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import requests
import json
from dotenv import load_dotenv
import cloudinary
import cloudinary.uploader
import cloudinary.api

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Upload configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Allowed extensions
ALLOWED_EXTENSIONS = {
    'png', 'jpg', 'jpeg', 'gif',  # images
    'mp4', 'webm',  # videos
    'pdf'  # documents
}

# Configure Cloudinary
cloudinary.config(
    cloud_name=os.environ.get('CLOUDINARY_CLOUD_NAME', 'dmdkogwxs'),
    api_key=os.environ.get('CLOUDINARY_API_KEY', '671216843669979'),
    api_secret=os.environ.get('CLOUDINARY_API_SECRET', 'Sahhyc9It7T3ZQ938Sl1aRFl9mA')
)

# Admin info from requirements
ADMIN_INFO = {
    'name': 'MOSES DANIEL FIYINFOLUWA [MR. DANIEL]',
    'phone': '07079396111',
    'email': 'mosesdanielfiyinfoluwa08@gmail.com',
    'telegram': 'https://t.me/Moses_Fi',
    'facebook': 'https://www.facebook.com/share/1AvQ25seSk/',
    'whatsapp_channel_1': 'https://whatsapp.com/channel/0029VakXg6oFCCoUDIhCaq2R',
    'whatsapp_channel_1_name': 'INTERDENOMINATIONAL ACADEMIC EXCELLENCE ™',
    'whatsapp_channel_2': 'https://whatsapp.com/channel/0029Vb7AbA09Bb5tMY0WMy3l',
    'whatsapp_channel_2_name': 'WAEC & NECO SUPPORT INSTITUTE NIGERIA ©️™️'
}

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ==================== MODELS ====================
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    comments = db.relationship('Comment', backref='author', lazy=True, cascade='all, delete-orphan')
    reactions = db.relationship('Reaction', backref='user', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    logo = db.Column(db.String(200), nullable=True)

    posts = db.relationship('Post', backref='category', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Category {self.name}>'

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete-orphan')
    reactions = db.relationship('Reaction', backref='post', lazy=True, cascade='all, delete-orphan')
    media = db.relationship('Media', backref='post', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Post {self.title}>'

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Comment by User {self.user_id} on Post {self.post_id}>'

class Reaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    emoji = db.Column(db.String(10), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('user_id', 'post_id', name='unique_user_post_reaction'),)

    def __repr__(self):
        return f'<Reaction {self.emoji} by User {self.user_id} on Post {self.post_id}>'

class Media(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    file_path = db.Column(db.String(500), nullable=True)  # Change to nullable=True
    file_type = db.Column(db.String(50), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    file_data = db.Column(db.LargeBinary, nullable=True)

    def __repr__(self):
        return f'<Media {self.filename}>'

# ==================== HELPER FUNCTIONS ====================
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_file(file, post_id):
    if file and allowed_file(file.filename):
        try:
            ext = file.filename.rsplit('.', 1)[1].lower()
            
            # Images and videos go to Cloudinary
            if ext in ['png', 'jpg', 'jpeg', 'gif']:
                upload_result = cloudinary.uploader.upload(
                    file,
                    folder=f"iae_exam_info/post_{post_id}",
                    resource_type="image"
                )
                media = Media(
                    filename=file.filename,
                    file_path=upload_result['secure_url'],
                    file_type='image',
                    post_id=post_id
                )
            elif ext in ['mp4', 'webm']:
                upload_result = cloudinary.uploader.upload(
                    file,
                    folder=f"iae_exam_info/post_{post_id}",
                    resource_type="video"
                )
                media = Media(
                    filename=file.filename,
                    file_path=upload_result['secure_url'],
                    file_type='video',
                    post_id=post_id
                )
            else:
                # PDFs go to database
                media = Media(
                    filename=file.filename,
                    file_path=None,
                    file_type='pdf',
                    post_id=post_id,
                    file_data=file.read()
                )
            
            db.session.add(media)
            print(f"✅ Uploaded: {file.filename} as {media.file_type}")
            return True
        except Exception as e:
            print(f"Upload error: {e}")
            return False
    return False

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ==================== ROUTES ====================
@app.route('/')
def index():
    category_id = request.args.get('category')
    if category_id:
        posts = Post.query.filter_by(category_id=category_id).order_by(Post.created_at.desc()).all()
    else:
        posts = Post.query.order_by(Post.created_at.desc()).all()
    categories = Category.query.all()
    return render_template('index.html', posts=posts, categories=categories)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
            return redirect(url_for('register'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'danger')
            return redirect(url_for('register'))

        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            is_admin=False
        )

        db.session.add(user)
        db.session.commit()

        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)

            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/user-dashboard')
@login_required
def user_dashboard():
    if current_user.is_admin:
        return redirect(url_for('admin_dashboard'))
    return render_template('user_dashboard.html', admin_info=ADMIN_INFO)

@app.route('/contact-admin', methods=['POST'])
@login_required
def contact_admin():
    name = request.form.get('name')
    email = request.form.get('email')
    message = request.form.get('message')

    whatsapp_msg = f"Name: {name}%0AEmail: {email}%0AMessage: {message}"
    whatsapp_url = f"https://wa.me/{ADMIN_INFO['phone']}?text={whatsapp_msg}"

    return jsonify({'whatsapp_url': whatsapp_url})

@app.route('/admin-dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        flash('Access denied', 'danger')
        return redirect(url_for('index'))

    posts = Post.query.order_by(Post.created_at.desc()).all()
    categories = Category.query.all()
    users = User.query.all()
    user_count = User.query.count()
    comment_count = Comment.query.count()
    reaction_count = Reaction.query.count()

    return render_template('admin_dashboard.html',
                         posts=posts,
                         categories=categories,
                         users=users,
                         user_count=user_count,
                         comment_count=comment_count,
                         reaction_count=reaction_count)

@app.route('/create-post', methods=['GET', 'POST'])
@login_required
def create_post():
    if not current_user.is_admin:
        flash('Access denied', 'danger')
        return redirect(url_for('index'))

    categories = Category.query.all()

    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        category_id = request.form.get('category_id')

        post = Post(
            title=title,
            content=content,
            category_id=category_id
        )
        db.session.add(post)
        db.session.flush()

        files = request.files.getlist('media_files')
        for file in files:
            if file and file.filename:
                save_file(file, post.id)

        db.session.commit()
        flash('Post created successfully!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('create_post.html', categories=categories)

@app.route('/edit-post/<int:post_id>', methods=['GET', 'POST'])
@login_required
def edit_post(post_id):
    if not current_user.is_admin:
        flash('Access denied', 'danger')
        return redirect(url_for('index'))

    post = Post.query.get_or_404(post_id)
    categories = Category.query.all()

    if request.method == 'POST':
        post.title = request.form.get('title')
        post.content = request.form.get('content')
        post.category_id = request.form.get('category_id')
        post.updated_at = datetime.utcnow()

        files = request.files.getlist('media_files')
        for file in files:
            if file and file.filename:
                save_file(file, post.id)

        db.session.commit()
        flash('Post updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('edit_post.html', post=post, categories=categories)

@app.route('/delete-post/<int:post_id>')
@login_required
def delete_post(post_id):
    if not current_user.is_admin:
        flash('Access denied', 'danger')
        return redirect(url_for('index'))

    post = Post.query.get_or_404(post_id)

    # Delete associated media
    for media in post.media:
        if media.file_type in ['image', 'video'] and media.file_path and 'cloudinary.com' in media.file_path:
            try:
                public_id = media.file_path.split('/')[-1].split('.')[0]
                folder = f"iae_exam_info/post_{post_id}"
                cloudinary.uploader.destroy(f"{folder}/{public_id}", resource_type=media.file_type)
            except:
                pass

    db.session.delete(post)
    db.session.commit()
    flash('Post deleted successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/delete-media/<int:media_id>')
@login_required
def delete_media(media_id):
    if not current_user.is_admin:
        flash('Access denied', 'danger')
        return redirect(url_for('index'))

    media = Media.query.get_or_404(media_id)

    # Delete from Cloudinary if it's an image/video
    if media.file_type in ['image', 'video'] and media.file_path and 'cloudinary.com' in media.file_path:
        try:
            public_id = media.file_path.split('/')[-1].split('.')[0]
            folder = f"iae_exam_info/post_{media.post_id}"
            cloudinary.uploader.destroy(f"{folder}/{public_id}", resource_type=media.file_type)
        except:
            pass

    db.session.delete(media)
    db.session.commit()
    flash('Media deleted successfully!', 'success')
    return redirect(url_for('edit_post', post_id=media.post_id))

@app.route('/post/<int:post_id>')
def view_post(post_id):
    post = Post.query.get_or_404(post_id)
    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.desc()).all()

    reaction_counts = {}
    for emoji in ['👍', '❤️', '😎', '🔥', '🙏']:
        reaction_counts[emoji] = Reaction.query.filter_by(post_id=post_id, emoji=emoji).count()

    user_reaction = None
    if current_user.is_authenticated:
        user_reaction = Reaction.query.filter_by(post_id=post_id, user_id=current_user.id).first()

    return render_template('post.html', post=post, comments=comments,
                         reaction_counts=reaction_counts, user_reaction=user_reaction)

@app.route('/comment/<int:post_id>', methods=['POST'])
@login_required
def add_comment(post_id):
    content = request.form.get('content')
    if content:
        comment = Comment(
            content=content,
            user_id=current_user.id,
            post_id=post_id
        )
        db.session.add(comment)
        db.session.commit()
        flash('Comment added', 'success')
    return redirect(url_for('view_post', post_id=post_id))

@app.route('/react/<int:post_id>', methods=['POST'])
@login_required
def add_reaction(post_id):
    emoji = request.form.get('emoji')
    if emoji in ['👍', '❤️', '😎', '🔥', '🙏']:
        existing = Reaction.query.filter_by(post_id=post_id, user_id=current_user.id).first()

        if existing:
            if existing.emoji == emoji:
                db.session.delete(existing)
            else:
                existing.emoji = emoji
        else:
            reaction = Reaction(
                emoji=emoji,
                user_id=current_user.id,
                post_id=post_id
            )
            db.session.add(reaction)

        db.session.commit()

    return redirect(url_for('view_post', post_id=post_id))

@app.route('/pdf/<int:media_id>')
def serve_pdf(media_id):
    media = Media.query.get_or_404(media_id)
    if media.file_type == 'pdf' and media.file_data:
        response = make_response(media.file_data)
        response.headers.set('Content-Type', 'application/pdf')
        response.headers.set('Content-Disposition', f'inline; filename={media.filename}')
        return response
    return 'File not found', 404

@app.route('/chat', methods=['GET', 'POST'])
@login_required
def chat():
    if request.method == 'POST':
        data = request.get_json()
        user_message = data.get('message', '')
        model = data.get('model', 'llama-3.3-70b-versatile')

        GROQ_API_KEY = os.environ.get('GROQ_API_KEY')
        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful educational assistant for Nigerian exam students. Help with WAEC, JAMB, NECO, NABTEB, IJMB, JUPEB exam preparation."
                },
                {
                    "role": "user",
                    "content": user_message
                }
            ],
            "temperature": 0.7,
            "max_tokens": 1000
        }

        models = ['llama-3.3-70b-versatile', 'llama-3.1-8b-instant', 'mixtral-8x7b-32768', 'gemma2-9b-it', 'llama-3.2-3b-preview']

        try:
            for m in models:
                payload['model'] = m
                response = requests.post(url, json=payload, headers=headers, timeout=30)
                if response.status_code == 200:
                    result = response.json()
                    ai_response = result['choices'][0]['message']['content']
                    return jsonify({'response': ai_response, 'model': m})

            return jsonify({'error': 'All models failed'}), 500

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return render_template('chat.html')

@app.route('/uploads/<subfolder>/<filename>')
def uploaded_file(subfolder, filename):
    """Fallback for local uploads - files now served from Cloudinary or DB"""
    return jsonify({'error': 'File not found'}), 404

@app.route('/admin-stats')
@login_required
def admin_stats():
    if not current_user.is_admin:
        return jsonify({'error': 'Unauthorized'}), 403
    return jsonify({
        'posts': Post.query.count(),
        'users': User.query.count(),
        'comments': Comment.query.count(),
        'reactions': Reaction.query.count()
    })

@app.route('/make-admin/<int:user_id>')
@login_required
def make_admin(user_id):
    # Only master admin (original admin) can manage admins
    if current_user.username != 'moses_daniel':
        flash('Only the master admin can manage admin privileges', 'danger')
        return redirect(url_for('admin_dashboard'))
    
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        user.is_admin = False
        flash(f'{user.username} is no longer an admin', 'info')
    else:
        user.is_admin = True
        flash(f'{user.username} is now an admin!', 'success')
    
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# ==================== DATABASE INITIALIZATION ====================
def init_db():
    with app.app_context():
        db.create_all()

        categories = [
            ('WAEC', 'waec.jpg'),
            ('JAMB', 'jamb.jpg'),
            ('NECO', 'neco.jpg'),
            ('NABTEB', 'nabteb.jpg'),
            ('IJMB', 'ijmb.jpg'),
            ('JUPEB', 'jupeb.jpg'),
            ('NECO GCE', 'neco_gce.jpg'),
            ('WAEC GCE', 'waec_gce.jpg'),
            ('NABTEB GCE', 'nabteb_gce.jpg')
        ]

        for cat_name, logo in categories:
            if not Category.query.filter_by(name=cat_name).first():
                category = Category(name=cat_name, logo=f'logos/{logo}')
                db.session.add(category)

        admin_username = os.environ.get('ADMIN_USERNAME', 'moses_daniel')
        admin_password = os.environ.get('ADMIN_PASSWORD', 'Admin@IAE2026Strong!')

        if not User.query.filter_by(username=admin_username).first():
            admin = User(
                username=admin_username,
                email='mosesdanielfiyinfoluwa08@gmail.com',
                password_hash=generate_password_hash(admin_password),
                is_admin=True
            )
            db.session.add(admin)

        db.session.commit()
        print("✅ Database initialized successfully!")

# ==================== RUN APP ====================
if __name__ == '__main__':
    init_db()
    app.run(debug=False, host='0.0.0.0', port=5000)
