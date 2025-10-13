-- Crear base de datos para la app de concentración
CREATE DATABASE IF NOT EXISTS concentration_app CHARACTER SET utf8mb4 COLLATE=utf8mb4_unicode_ci;
USE concentration_app;

-- Tabla de usuarios
CREATE TABLE IF NOT EXISTS users (
	id INT AUTO_INCREMENT PRIMARY KEY,
	username VARCHAR(100) NOT NULL UNIQUE,
	email VARCHAR(255) NOT NULL UNIQUE,
	password_hash VARCHAR(255) NOT NULL,
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
	INDEX idx_username (username),
	INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de técnicas de concentración
CREATE TABLE IF NOT EXISTS techniques (
	id INT AUTO_INCREMENT PRIMARY KEY,
	name VARCHAR(100) NOT NULL,
	description TEXT,
	default_duration INT NOT NULL COMMENT 'Duración en minutos',
	icon VARCHAR(50),
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de sesiones de concentración
CREATE TABLE IF NOT EXISTS sessions (
	id INT AUTO_INCREMENT PRIMARY KEY,
	user_id INT NOT NULL,
	technique VARCHAR(100) NOT NULL,
	duration INT NOT NULL COMMENT 'Duración en minutos',
	effectiveness INT DEFAULT 0 COMMENT 'Porcentaje de efectividad (0-100)',
	completed BOOLEAN DEFAULT FALSE,
	notes TEXT,
	started_at TIMESTAMP NULL,
	completed_at TIMESTAMP NULL,
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
	FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
	INDEX idx_user_date (user_id, created_at),
	INDEX idx_technique (technique),
	INDEX idx_completed (completed)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de objetivos diarios/semanales
CREATE TABLE IF NOT EXISTS goals (
	id INT AUTO_INCREMENT PRIMARY KEY,
	user_id INT NOT NULL,
	goal_type ENUM('daily', 'weekly', 'monthly') NOT NULL,
	target_minutes INT NOT NULL,
	target_sessions INT DEFAULT 0,
	start_date DATE NOT NULL,
	end_date DATE NOT NULL,
	completed BOOLEAN DEFAULT FALSE,
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
	INDEX idx_user_goals (user_id, goal_type, start_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de estadísticas diarias (para optimizar consultas)
CREATE TABLE IF NOT EXISTS daily_stats (
	id INT AUTO_INCREMENT PRIMARY KEY,
	user_id INT NOT NULL,
	date DATE NOT NULL,
	total_minutes INT DEFAULT 0,
	total_sessions INT DEFAULT 0,
	completed_sessions INT DEFAULT 0,
	avg_effectiveness DECIMAL(5,2) DEFAULT 0,
	created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
	FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
	UNIQUE KEY unique_user_date (user_id, date),
	INDEX idx_user_date (user_id, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============ DATOS INICIALES ============

-- Insertar usuario de prueba (contraseña: test123)
INSERT INTO users (username, email, password_hash) VALUES
('usuario_demo', 'demo@example.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5oeS67FPCPSVe');

-- Insertar técnicas de concentración predefinidas
INSERT INTO techniques (name, description, default_duration, icon) VALUES
('Pomodoro Clásico', 'Trabaja durante 25 minutos seguidos de un descanso de 5 minutos', 25, '🍅'),
('Concentración Profunda', 'Sesión extendida de concentración profunda sin interrupciones', 45, '🎯'),
('Sprints Rápidos', 'Sesiones cortas e intensas de 15 minutos', 15, '⚡'),
('Ultra Focus', 'Sesión larga de 90 minutos para tareas complejas', 90, '🔥'),
('Técnica 52-17', 'Trabaja 52 minutos y descansa 17 minutos', 52, '⏱️');

-- Insertar sesiones de ejemplo para el usuario demo (ID=1)
INSERT INTO sessions (user_id, technique, duration, effectiveness, completed, notes, created_at, started_at, completed_at) VALUES
(1, 'Concentración Profunda', 45, 95, TRUE, 'Trabajo muy productivo', NOW(), NOW(), DATE_ADD(NOW(), INTERVAL 45 MINUTE)),
(1, 'Pomodoro Clásico', 25, 88, TRUE, '', DATE_SUB(NOW(), INTERVAL 1 HOUR), DATE_SUB(NOW(), INTERVAL 1 HOUR), DATE_SUB(NOW(), INTERVAL 35 MINUTE)),
(1, 'Pomodoro Clásico', 25, 92, TRUE, 'Excelente concentración', DATE_SUB(NOW(), INTERVAL 2 HOUR), DATE_SUB(NOW(), INTERVAL 2 HOUR), DATE_SUB(NOW(), INTERVAL 95 MINUTE));

-- Insertar objetivo semanal de ejemplo
INSERT INTO goals (user_id, goal_type, target_minutes, target_sessions, start_date, end_date) VALUES
(1, 'weekly', 300, 10, DATE_SUB(CURDATE(), INTERVAL WEEKDAY(CURDATE()) DAY), DATE_ADD(DATE_SUB(CURDATE(), INTERVAL WEEKDAY(CURDATE()) DAY), INTERVAL 6 DAY));

-- ============ VISTAS ÚTILES ============

CREATE OR REPLACE VIEW weekly_stats AS
SELECT 
	s.user_id,
	YEARWEEK(s.created_at) as year_week,
	COUNT(*) as total_sessions,
	SUM(CASE WHEN s.completed = TRUE THEN 1 ELSE 0 END) as completed_sessions,
	SUM(s.duration) as total_minutes,
	AVG(CASE WHEN s.completed = TRUE THEN s.effectiveness ELSE NULL END) as avg_effectiveness
FROM sessions s
GROUP BY s.user_id, YEARWEEK(s.created_at);

CREATE OR REPLACE VIEW monthly_stats AS
SELECT 
	s.user_id,
	YEAR(s.created_at) as year,
	MONTH(s.created_at) as month,
	COUNT(*) as total_sessions,
	SUM(CASE WHEN s.completed = TRUE THEN 1 ELSE 0 END) as completed_sessions,
	SUM(s.duration) as total_minutes,
	AVG(CASE WHEN s.completed = TRUE THEN s.effectiveness ELSE NULL END) as avg_effectiveness
FROM sessions s
GROUP BY s.user_id, YEAR(s.created_at), MONTH(s.created_at);

-- ============ PROCEDIMIENTOS Y TRIGGERS ============

DELIMITER //

CREATE PROCEDURE update_daily_stats(IN p_user_id INT, IN p_date DATE)
BEGIN
	INSERT INTO daily_stats (user_id, date, total_minutes, total_sessions, completed_sessions, avg_effectiveness)
	SELECT 
		user_id,
		DATE(created_at) as date,
		SUM(duration) as total_minutes,
		COUNT(*) as total_sessions,
		SUM(CASE WHEN completed = TRUE THEN 1 ELSE 0 END) as completed_sessions,
		AVG(CASE WHEN completed = TRUE THEN effectiveness ELSE NULL END) as avg_effectiveness
	FROM sessions
	WHERE user_id = p_user_id AND DATE(created_at) = p_date
	GROUP BY user_id, DATE(created_at)
	ON DUPLICATE KEY UPDATE
		total_minutes = VALUES(total_minutes),
		total_sessions = VALUES(total_sessions),
		completed_sessions = VALUES(completed_sessions),
		avg_effectiveness = VALUES(avg_effectiveness),
		updated_at = CURRENT_TIMESTAMP;
END //

DELIMITER ;

DELIMITER //

CREATE TRIGGER after_session_insert
AFTER INSERT ON sessions
FOR EACH ROW
BEGIN
	CALL update_daily_stats(NEW.user_id, DATE(NEW.created_at));
END //

CREATE TRIGGER after_session_update
AFTER UPDATE ON sessions
FOR EACH ROW
BEGIN
	CALL update_daily_stats(NEW.user_id, DATE(NEW.created_at));
END //

DELIMITER ;

CREATE INDEX IF NOT EXISTS idx_sessions_effectiveness ON sessions(effectiveness) WHERE completed = TRUE;
CREATE INDEX IF NOT EXISTS idx_sessions_created_completed ON sessions(created_at, completed);

SELECT 'Base de datos creada exitosamente' as status;
SELECT COUNT(*) as total_users FROM users;
SELECT COUNT(*) as total_techniques FROM techniques;
SELECT COUNT(*) as total_sessions FROM sessions;
SELECT COUNT(*) as total_goals FROM goals;
