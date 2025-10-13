from flask import Blueprint, request, jsonify, current_app
import pymysql
import pymysql.cursors
from datetime import datetime
import os

# --- Blueprint Definition ---
concentration_bp = Blueprint('concentration', __name__)

# --- Database Configuration & Connection ---
# Esta configuración se leerá de las variables de entorno (.env)
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'db': os.getenv('MYSQL_DB', 'concentration_app'),
    'cursorclass': pymysql.cursors.DictCursor,
    'autocommit': False,
}

def get_db_connection():
    """Establece conexión con la base de datos o devuelve None si falla."""
    try:
        return pymysql.connect(**DB_CONFIG)
    except Exception as e:
        current_app.logger.warning('Concentration DB connection failed: %s', e)
        return None

def db_or_mock(conn):
    """Determina si se debe usar mock data."""
    return conn is None

# --- Mock Data (para cuando la DB no está disponible) ---
MOCK_SESSIONS = [{'id': 1, 'technique': 'Pomodoro', 'duration': 25, 'effectiveness': 80, 'completed': True, 'notes': 'Sesión de prueba', 'created_at': '2025-10-12 10:00:00'}]
MOCK_STATS = {'weekMinutes': 40, 'completedSessions': 5, 'streak': 3, 'effectiveness': 75}
MOCK_WEEKLY = [{'day': 'Lun', 'minutes': 30}, {'day': 'Mar', 'minutes': 20}]
MOCK_MONTHLY = [{'week': 'Sem 1', 'minutes': 120}, {'week': 'Sem 2', 'minutes': 90}]
MOCK_TECHNIQUES = [{'technique': 'Pomodoro', 'percentage': 60, 'count': 6, 'totalDuration': 150, 'avgEffectiveness': 80}]
MOCK_INSIGHTS = {'improvement': 10, 'bestDay': 'Martes', 'avgDuration': 35, 'favoriteTechnique': 'Pomodoro'}

# --- Endpoints ---

@concentration_bp.route('/stats', methods=['GET'])
def get_stats():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_STATS)
    
    try:
        with conn.cursor() as cur:
            # Minutos esta semana
            cur.execute("SELECT COALESCE(SUM(duration), 0) as week_minutes FROM sessions WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) AND user_id = 1")
            week_minutes = cur.fetchone()['week_minutes']

            # Sesiones completadas totales
            cur.execute("SELECT COUNT(*) as completed FROM sessions WHERE completed = TRUE AND user_id = 1")
            completed_sessions = cur.fetchone()['completed']

            # Días consecutivos (streak)
            cur.execute("SELECT COUNT(DISTINCT DATE(created_at)) as streak FROM sessions WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) AND user_id = 1")
            streak = cur.fetchone()['streak']

            # Efectividad promedio
            cur.execute("SELECT COALESCE(AVG(effectiveness), 0) as avg_effectiveness FROM sessions WHERE completed = TRUE AND user_id = 1")
            row = cur.fetchone()
            effectiveness = int(row['avg_effectiveness']) if row and row.get('avg_effectiveness') is not None else 0

        return jsonify({
            'weekMinutes': int(week_minutes),
            'completedSessions': int(completed_sessions),
            'streak': int(streak),
            'effectiveness': int(effectiveness)
        })
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/sessions', methods=['GET'])
def get_sessions():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_SESSIONS)

    try:
        with conn.cursor() as cur:
            technique = request.args.get('technique', None)
            page = int(request.args.get('page', 1))
            per_page = int(request.args.get('per_page', 10))
            offset = (page - 1) * per_page

            query = "SELECT id, technique, duration, effectiveness, completed, notes, created_at FROM sessions WHERE user_id = 1"
            params = []

            if technique and technique != 'Todas las técnicas':
                query += " AND technique = %s"
                params.append(technique)
            
            query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
            params.extend([per_page, offset])

            cur.execute(query, tuple(params))
            sessions = cur.fetchall()

            for session in sessions:
                if isinstance(session.get('created_at'), (datetime,)):
                    session['created_at'] = session['created_at'].strftime('%Y-%m-%d %H:%M:%S')

            return jsonify(sessions)
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/sessions', methods=['POST'])
def create_session():
    data = request.json or {}
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify({'id': 9999, 'message': 'Sesión (simulada) creada exitosamente'}), 201
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO sessions (user_id, technique, duration, effectiveness, completed, notes, started_at, completed_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                1,  # user_id fijo por ahora
                data.get('technique'),
                data.get('duration'),
                data.get('effectiveness', 0),
                data.get('completed', True),
                data.get('notes', ''),
                data.get('started_at'),
                data.get('completed_at')
            ))
            conn.commit()
            session_id = cur.lastrowid
        return jsonify({'id': session_id, 'message': 'Sesión creada exitosamente'}), 201
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/progress/weekly', methods=['GET'])
def get_weekly_progress():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_WEEKLY)
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DAYNAME(created_at) as day, SUM(duration) as minutes
                FROM sessions
                WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) AND user_id = 1
                GROUP BY DATE(created_at), DAYNAME(created_at)
                ORDER BY DATE(created_at)
            """)
            data = cur.fetchall()

        day_map = {'Monday': 'Lun', 'Tuesday': 'Mar', 'Wednesday': 'Mié', 'Thursday': 'Jue', 'Friday': 'Vie', 'Saturday': 'Sáb', 'Sunday': 'Dom'}
        result = [{'day': day_map.get(item['day'], item['day']), 'minutes': int(item['minutes'])} for item in data]
        return jsonify(result)
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/progress/monthly', methods=['GET'])
def get_monthly_progress():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_MONTHLY)
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    CONCAT('Sem ', WEEK(created_at) - WEEK(DATE_SUB(created_at, INTERVAL DAYOFMONTH(created_at)-1 DAY)) + 1) as week,
                    SUM(duration) as minutes
                FROM sessions
                WHERE MONTH(created_at) = MONTH(CURDATE()) AND YEAR(created_at) = YEAR(CURDATE()) AND user_id = 1
                GROUP BY WEEK(created_at)
                ORDER BY WEEK(created_at)
            """)
            data = cur.fetchall()

        result = [{'week': item['week'], 'minutes': int(item['minutes'])} for item in data]
        return jsonify(result)
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/techniques/stats', methods=['GET'])
def get_technique_stats():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_TECHNIQUES)
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT technique, COUNT(*) as count, SUM(duration) as total_duration, AVG(effectiveness) as avg_effectiveness
                FROM sessions
                WHERE completed = TRUE AND user_id = 1
                GROUP BY technique
                ORDER BY count DESC
            """)
            data = cur.fetchall()

        total = sum(item['count'] for item in data) if data else 0
        result = [{
            'technique': item['technique'],
            'percentage': int((item['count'] / total * 100) if total > 0 else 0),
            'count': int(item['count']),
            'totalDuration': int(item['total_duration']) if item.get('total_duration') is not None else 0,
            'avgEffectiveness': int(item['avg_effectiveness']) if item.get('avg_effectiveness') is not None else 0
        } for item in data]
        return jsonify(result)
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/insights', methods=['GET'])
def get_insights():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_INSIGHTS)
    
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DAYNAME(created_at) as day, AVG(duration) as avg_duration
                FROM sessions WHERE user_id = 1
                GROUP BY DAYNAME(created_at) ORDER BY avg_duration DESC LIMIT 1
            """)
            best_day = cur.fetchone()

            cur.execute("""
                SELECT technique, COUNT(*) as count FROM sessions
                WHERE user_id = 1 GROUP BY technique ORDER BY count DESC LIMIT 1
            """)
            favorite_technique = cur.fetchone()

            cur.execute("""
                SELECT 
                    SUM(CASE WHEN DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) THEN duration ELSE 0 END) as this_week,
                    SUM(CASE WHEN DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 14 DAY) 
                        AND DATE(created_at) < DATE_SUB(CURDATE(), INTERVAL 7 DAY) THEN duration ELSE 0 END) as last_week
                FROM sessions WHERE user_id = 1
            """)
            weeks_data = cur.fetchone()

        improvement = 0
        if weeks_data and weeks_data.get('last_week') and weeks_data['last_week'] > 0:
            improvement = int(((weeks_data['this_week'] - weeks_data['last_week']) / weeks_data['last_week']) * 100)

        day_map = {
            'Monday': 'Lunes', 'Tuesday': 'Martes', 'Wednesday': 'Miércoles',
            'Thursday': 'Jueves', 'Friday': 'Viernes', 'Saturday': 'Sábados', 'Sunday': 'Domingos'
        }

        return jsonify({
            'improvement': improvement,
            'bestDay': day_map.get(best_day['day'], best_day['day']) if best_day else 'N/A',
            'avgDuration': int(best_day['avg_duration']) if best_day and best_day.get('avg_duration') is not None else 0,
            'favoriteTechnique': favorite_technique['technique'] if favorite_technique else 'N/A'
        })
    finally:
        if conn:
            conn.close()

@concentration_bp.route('/health', methods=['GET'])
def health_check():
    conn = get_db_connection()
    db_reachable = not db_or_mock(conn)
    if conn:
        conn.close()
    return jsonify({
        'status': 'ok', 
        'message': 'API de concentración funcionando', 
        'db': 'connected' if db_reachable else 'unavailable'
    })