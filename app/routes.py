from flask import Blueprint, render_template, jsonify, redirect, url_for
from flask_login import login_required, current_user

bp = Blueprint('main', __name__)

@bp.route('/')
@login_required
def index():
    # Mock report data
    reports = [
        {'id': 1, 'title': '2023年政务舆情年度分析报告', 'date': '2023-12-31', 'status': '已发布'},
        {'id': 2, 'title': '2024年第一季度突发事件监测简报', 'date': '2024-03-31', 'status': '已发布'},
        {'id': 3, 'title': '某行业政策落地效果评估报告', 'date': '2024-05-20', 'status': '审核中'},
    ]
    return render_template('index.html', reports=reports)

@bp.route('/health')
def health():
    return jsonify({'status': 'ok'})
