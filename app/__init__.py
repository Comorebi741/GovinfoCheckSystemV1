import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login = LoginManager()
login.login_view = 'auth.login'

def create_app():
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), '..', 'static'), template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'))
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev')
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    db_file = os.path.join(project_root, 'app.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_file
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    from .models import Setting, User, Role
    db.init_app(app)
    login.init_app(app)

    @login.user_loader
    def load_user(id):
        return User.query.get(int(id))
    
    # Context processor to inject settings into all templates
    @app.context_processor
    def inject_settings():
        try:
            settings = {s.key: s.value for s in Setting.query.all()}
            return dict(settings=settings)
        except:
            return dict(settings={})

    with app.app_context():
        db.create_all()
        # Init Roles
        if not Role.query.first():
            admin_role = Role(name='admin')
            user_role = Role(name='user')
            db.session.add_all([admin_role, user_role])
            db.session.commit()
            
        # Seed admin user if not exists
        if not User.query.filter_by(username='admin').first():
            admin_role = Role.query.filter_by(name='admin').first()
            admin = User(username='admin', role='admin', role_id=admin_role.id)
            admin.set_password('admin')
            db.session.add(admin)
            # Seed initial settings
            if not Setting.query.filter_by(key='app_name').first():
                db.session.add(Setting(key='app_name', value='政企智能舆情分析系统'))
            db.session.commit()

    from .routes import bp
    app.register_blueprint(bp)
    
    from .auth import bp as auth_bp
    app.register_blueprint(auth_bp)

    from .admin import bp as admin_bp
    app.register_blueprint(admin_bp)

    return app
