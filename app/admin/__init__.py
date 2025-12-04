from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import User, Setting, db
from werkzeug.security import generate_password_hash

bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.before_request
@login_required
def require_admin():
    if current_user.role != 'admin':
        flash('您没有权限访问该页面')
        return redirect(url_for('main.index'))

@bp.route('/users')
def users():
    users = User.query.all()
    return render_template('admin/users.html', users=users)

@bp.route('/users/add', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在')
        else:
            user = User(username=username, role=role)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash('用户添加成功')
            return redirect(url_for('admin.users'))
            
    return render_template('admin/user_form.html')

@bp.route('/users/delete/<int:id>')
def delete_user(id):
    if id == current_user.id:
        flash('不能删除自己')
        return redirect(url_for('admin.users'))
        
    user = User.query.get_or_404(id)
    db.session.delete(user)
    db.session.commit()
    flash('用户删除成功')
    return redirect(url_for('admin.users'))

@bp.route('/settings', methods=['GET', 'POST'])
def settings():
    if request.method == 'POST':
        app_name = request.form.get('app_name')
        # Save settings
        s_name = Setting.query.filter_by(key='app_name').first()
        if not s_name:
            s_name = Setting(key='app_name')
            db.session.add(s_name)
        s_name.value = app_name
        
        db.session.commit()
        flash('设置已更新')
        
    settings = {s.key: s.value for s in Setting.query.all()}
    return render_template('admin/settings.html', settings=settings)
