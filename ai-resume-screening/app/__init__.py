from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import json
import uuid
from datetime import datetime

def create_app(config_name='development'):
    app = Flask(__name__, template_folder='templates', static_folder='static')

    from config import config
    app.config.from_object(config[config_name])

    CORS(app)

    # Initialize database
    from app.models import DatabaseManager
    db_manager = DatabaseManager()

    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)

    @app.route('/')
    def index():
        return render_template('dashboard.html')

    @app.route('/api/health')
    def health_check():
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'version': '1.0.0'
        })

    @app.route('/api/candidates', methods=['GET'])
    def get_candidates():
        try:
            conn = db_manager.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM candidates ORDER BY created_at DESC LIMIT 100')
            candidates = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return jsonify({'candidates': candidates})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/candidates', methods=['POST'])
    def create_candidate():
        try:
            data = request.get_json()
            if not data.get('name') or not data.get('email'):
                return jsonify({'error': 'Name and email are required'}), 400

            candidate_id = str(uuid.uuid4())
            conn = db_manager.get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO candidates (id, name, email, phone, total_experience, status)
                VALUES (?, ?, ?, ?, ?, 'active')
            """, (candidate_id, data['name'], data['email'], 
                 data.get('phone'), data.get('total_experience', 0)))

            conn.commit()
            conn.close()

            return jsonify({'candidate_id': candidate_id, 'status': 'created'}), 201
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/jobs', methods=['GET'])
    def get_jobs():
        try:
            conn = db_manager.get_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM jobs ORDER BY created_at DESC')
            jobs = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return jsonify({'jobs': jobs})
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/analytics/dashboard')
    def get_dashboard_analytics():
        try:
            conn = db_manager.get_connection()
            cursor = conn.cursor()

            cursor.execute('SELECT COUNT(*) as count FROM candidates')
            total_candidates = cursor.fetchone()['count']

            cursor.execute('SELECT COUNT(*) as count FROM jobs')
            total_jobs = cursor.fetchone()['count']

            conn.close()

            return jsonify({
                'total_candidates': total_candidates,
                'active_jobs': total_jobs,
                'scheduled_interviews': 0,
                'recent_bias_violations': 0,
                'system_status': 'healthy'
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return app