from flask import Flask, request, jsonify
from flask_cors import CORS
import pymysql
import pymysql.cursors
from datetime import datetime
import os
from dotenv import load_dotenv
import logging
import traceback

load_dotenv()

app = Flask(__name__)
CORS(app)

# Setup file logging for easier debugging of runtime errors
log_path = os.path.join(os.path.dirname(__file__), 'backend.log')
handler = logging.FileHandler(log_path)
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s %(levelname)s %(message)s')
handler.setFormatter(formatter)
app.logger.addHandler(handler)
app.logger.setLevel(logging.DEBUG)

# Configuración de MySQL desde variables de entorno o valores por defecto
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST', 'localhost'),
    'user': os.getenv('MYSQL_USER', 'root'),
    'password': os.getenv('MYSQL_PASSWORD', ''),
    'db': os.getenv('MYSQL_DB', 'concentration_app'),
    'cursorclass': pymysql.cursors.DictCursor,
    'autocommit': False,
}

def get_db_connection():
    try:
        return pymysql.connect(**DB_CONFIG)
    except Exception as e:
        # Don't raise here; caller will handle None and we can provide mock data
        app.logger.warning('DB connection failed: %s', e)
        return None

# Simple mock data used when DB is not reachable
MOCK_SESSIONS = [
    {
        'id': 1,
        'technique': 'Pomodoro',
        'duration': 25,
        'effectiveness': 80,
        'completed': True,
        'notes': 'Sesión de prueba',
        'created_at': '2025-10-12 10:00:00'
    },
    {
        'id': 2,
        'technique': 'Meditación',
        'duration': 15,
        'effectiveness': 70,
        'completed': True,
        'notes': '',
        'created_at': '2025-10-11 09:00:00'
    }
]

MOCK_STATS = {
    'weekMinutes': 40,
    'completedSessions': 5,
    'streak': 3,
    'effectiveness': 75
}

MOCK_WEEKLY = [
    {'day': 'Lun', 'minutes': 30},
    {'day': 'Mar', 'minutes': 20},
    {'day': 'Mié', 'minutes': 10},
    {'day': 'Jue', 'minutes': 0},
    {'day': 'Vie', 'minutes': 0},
    {'day': 'Sáb', 'minutes': 0},
    {'day': 'Dom', 'minutes': 0},
]

MOCK_MONTHLY = [
    {'week': 'Sem 1', 'minutes': 120},
    {'week': 'Sem 2', 'minutes': 90}
]

MOCK_TECHNIQUES = [
    {'technique': 'Pomodoro', 'percentage': 60, 'count': 6, 'totalDuration': 150, 'avgEffectiveness': 80},
    {'technique': 'Meditación', 'percentage': 40, 'count': 4, 'totalDuration': 60, 'avgEffectiveness': 70},
]

MOCK_INSIGHTS = {
    'improvement': 10,
    'bestDay': 'Martes',
    'avgDuration': 35,
    'favoriteTechnique': 'Pomodoro'
}

def db_or_mock(conn):
    return conn is None


# Global exception handler to capture tracebacks to the log file
@app.errorhandler(Exception)
def handle_exception(e):
    tb = traceback.format_exc()
    app.logger.error('Unhandled exception:\n%s', tb)
    # Return JSON error for client
    # Also append the traceback to the backend.log file to ensure it's persisted
    try:
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(tb + "\n")
    except Exception:
        pass
    return jsonify({'error': 'internal_server_error', 'message': str(e)}), 500


@app.before_request
def log_request_info():
    try:
        app.logger.debug('Incoming request: %s %s', request.method, request.path)
        # also write a compact record to the log file
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f"REQUEST {request.method} {request.path}\n")
    except Exception:
        pass

# ============ ENDPOINTS ============

@app.route('/api/stats', methods=['GET'])
def get_stats():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_STATS)
    cur = conn.cursor()
    # Minutos esta semana
    cur.execute("""
        SELECT COALESCE(SUM(duration), 0) as week_minutes
        FROM sessions
        WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        AND user_id = 1
    """)
    week_minutes = cur.fetchone()['week_minutes']

    # Sesiones completadas totales
    cur.execute("""
        SELECT COUNT(*) as completed
        FROM sessions
        WHERE completed = TRUE AND user_id = 1
    """)
    completed_sessions = cur.fetchone()['completed']

    # Días consecutivos (streak)
    cur.execute("""
        SELECT COUNT(DISTINCT DATE(created_at)) as streak
        FROM sessions
        WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        AND user_id = 1
    """)
    streak = cur.fetchone()['streak']

    # Efectividad promedio
    cur.execute("""
        SELECT COALESCE(AVG(effectiveness), 0) as avg_effectiveness
        FROM sessions
        WHERE completed = TRUE AND user_id = 1
    """)
    row = cur.fetchone()
    effectiveness = int(row['avg_effectiveness']) if row and row.get('avg_effectiveness') is not None else 0

    cur.close()
    conn.close()

    return jsonify({
        'weekMinutes': int(week_minutes),
        'completedSessions': int(completed_sessions),
        'streak': int(streak),
        'effectiveness': int(effectiveness)
    })


@app.route('/api/sessions', methods=['GET'])
def get_sessions():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_SESSIONS)
    cur = conn.cursor()

    technique = request.args.get('technique', None)
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    offset = (page - 1) * per_page

    query = """
        SELECT 
            id,
            technique,
            duration,
            effectiveness,
            completed,
            notes,
            created_at
        FROM sessions
        WHERE user_id = 1
    """

    if technique and technique != 'Todas las técnicas':
        query += " AND technique = %s"
        cur.execute(query + " ORDER BY created_at DESC LIMIT %s OFFSET %s", (technique, per_page, offset))
    else:
        cur.execute(query + " ORDER BY created_at DESC LIMIT %s OFFSET %s", (per_page, offset))

    sessions = cur.fetchall()

    # Formatear fechas
    for session in sessions:
        if isinstance(session.get('created_at'), (datetime,)):
            session['created_at'] = session['created_at'].strftime('%Y-%m-%d %H:%M:%S')

    cur.close()
    conn.close()

    return jsonify(sessions)


@app.route('/api/sessions', methods=['POST'])
def create_session():
    data = request.json or {}
    conn = get_db_connection()
    if db_or_mock(conn):
        # In mock mode just return a fake id
        return jsonify({'id': 9999, 'message': 'Sesión (simulada) creada exitosamente'}), 201
    cur = conn.cursor()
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
    cur.close()
    conn.close()

    return jsonify({'id': session_id, 'message': 'Sesión creada exitosamente'}), 201


@app.route('/api/progress/weekly', methods=['GET'])
def get_weekly_progress():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_WEEKLY)
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            DAYNAME(created_at) as day,
            SUM(duration) as minutes
        FROM sessions
        WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
        AND user_id = 1
        GROUP BY DATE(created_at), DAYNAME(created_at)
        ORDER BY DATE(created_at)
    """)

    data = cur.fetchall()
    cur.close()
    conn.close()

    day_map = {
        'Monday': 'Lun',
        'Tuesday': 'Mar',
        'Wednesday': 'Mié',
        'Thursday': 'Jue',
        'Friday': 'Vie',
        'Saturday': 'Sáb',
        'Sunday': 'Dom'
    }

    result = [{'day': day_map.get(item['day'], item['day']), 'minutes': int(item['minutes'])} for item in data]

    return jsonify(result)


@app.route('/api/progress/monthly', methods=['GET'])
def get_monthly_progress():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_MONTHLY)
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            CONCAT('Sem ', WEEK(created_at) - WEEK(DATE_SUB(created_at, INTERVAL DAYOFMONTH(created_at)-1 DAY)) + 1) as week,
            SUM(duration) as minutes
        FROM sessions
        WHERE MONTH(created_at) = MONTH(CURDATE())
        AND YEAR(created_at) = YEAR(CURDATE())
        AND user_id = 1
        GROUP BY WEEK(created_at)
        ORDER BY WEEK(created_at)
    """)

    data = cur.fetchall()
    cur.close()
    conn.close()

    result = [{'week': item['week'], 'minutes': int(item['minutes'])} for item in data]

    return jsonify(result)


@app.route('/api/techniques/stats', methods=['GET'])
def get_technique_stats():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_TECHNIQUES)
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            technique,
            COUNT(*) as count,
            SUM(duration) as total_duration,
            AVG(effectiveness) as avg_effectiveness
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
    cur.close()
    conn.close()

    return jsonify(result)


@app.route('/api/insights', methods=['GET'])
def get_insights():
    conn = get_db_connection()
    if db_or_mock(conn):
        return jsonify(MOCK_INSIGHTS)
    cur = conn.cursor()

    cur.execute("""
        SELECT 
            DAYNAME(created_at) as day,
            AVG(duration) as avg_duration
        FROM sessions
        WHERE user_id = 1
        GROUP BY DAYNAME(created_at)
        ORDER BY avg_duration DESC
        LIMIT 1
    """)
    best_day = cur.fetchone()

    cur.execute("""
        SELECT technique, COUNT(*) as count
        FROM sessions
        WHERE user_id = 1
        GROUP BY technique
        ORDER BY count DESC
        LIMIT 1
    """)
    favorite_technique = cur.fetchone()

    cur.execute("""
        SELECT 
            SUM(CASE WHEN DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) THEN duration ELSE 0 END) as this_week,
            SUM(CASE WHEN DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 14 DAY) 
                AND DATE(created_at) < DATE_SUB(CURDATE(), INTERVAL 7 DAY) THEN duration ELSE 0 END) as last_week
        FROM sessions
        WHERE user_id = 1
    """)
    weeks_data = cur.fetchone()

    cur.close()
    conn.close()

    improvement = 0
    if weeks_data and weeks_data.get('last_week') and weeks_data['last_week'] > 0:
        improvement = int(((weeks_data['this_week'] - weeks_data['last_week']) / weeks_data['last_week']) * 100)

    day_map = {
        'Monday': 'Lunes',
        'Tuesday': 'Martes',
        'Wednesday': 'Miércoles',
        'Thursday': 'Jueves',
        'Friday': 'Viernes',
        'Saturday': 'Sábados',
        'Sunday': 'Domingos'
    }

    return jsonify({
        'improvement': improvement,
        'bestDay': day_map.get(best_day['day'], best_day['day']) if best_day else 'N/A',
        'avgDuration': int(best_day['avg_duration']) if best_day and best_day.get('avg_duration') is not None else 0,
        'favoriteTechnique': favorite_technique['technique'] if favorite_technique else 'N/A'
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    # return db status too
    conn = get_db_connection()
    db_reachable = not db_or_mock(conn)
    return jsonify({'status': 'ok', 'message': 'API funcionando correctamente', 'db': 'connected' if db_reachable else 'unavailable'})


if __name__ == '__main__':
    # Run without the automatic reloader to keep a single stable process (helps testing from scripts)
    app.run(debug=False, use_reloader=False, host='0.0.0.0', port=int(os.getenv('PORT', '5000')))
