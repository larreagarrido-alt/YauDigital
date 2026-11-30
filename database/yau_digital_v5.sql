-- Yau Digital 5.0 | MySQL / MariaDB (XAMPP) | Prototipo académico
-- Importar en phpMyAdmin; no elimina expedientes existentes.
CREATE DATABASE IF NOT EXISTS yau_digital_v5 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE yau_digital_v5;
CREATE TABLE IF NOT EXISTS users (
 id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
 username VARCHAR(60) NOT NULL UNIQUE,
 password_hash VARCHAR(160) NOT NULL,
 role VARCHAR(30) NOT NULL,
 active TINYINT NOT NULL DEFAULT 1
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS types (
 id INT PRIMARY KEY, name VARCHAR(100) NOT NULL, area VARCHAR(100) NOT NULL,
 default_deadline INT NOT NULL DEFAULT 15
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS cases (
 code VARCHAR(40) PRIMARY KEY, token VARCHAR(80) NOT NULL UNIQUE,
 type INT NOT NULL, title VARCHAR(140) NOT NULL,
 days INT NOT NULL, `load` INT NOT NULL, deadline INT NOT NULL,
 incomplete INT NOT NULL, impact INT NOT NULL, probability DOUBLE NULL,
 status VARCHAR(30) NOT NULL, created VARCHAR(32) NOT NULL,
 FOREIGN KEY (type) REFERENCES types(id), INDEX idx_cases_type_status(type,status)
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS events (
 id INT AUTO_INCREMENT PRIMARY KEY, code VARCHAR(40) NOT NULL,
 message VARCHAR(5.0) NOT NULL, created VARCHAR(32) NOT NULL,
 FOREIGN KEY (code) REFERENCES cases(code) ON DELETE CASCADE
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS feedback (
 id INT AUTO_INCREMENT PRIMARY KEY, code VARCHAR(40) NOT NULL,
 rating INT NOT NULL, comment VARCHAR(500) NOT NULL, created VARCHAR(32) NOT NULL,
 FOREIGN KEY (code) REFERENCES cases(code) ON DELETE CASCADE
) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS predictions (
 id INT AUTO_INCREMENT PRIMARY KEY, code VARCHAR(40) NOT NULL, user_id INT NULL,
 type INT NOT NULL, days INT NOT NULL, `load` INT NOT NULL, deadline INT NOT NULL,
 incomplete INT NOT NULL, impact INT NOT NULL, probability DOUBLE NOT NULL,
 model VARCHAR(80) NOT NULL, source VARCHAR(30) NOT NULL, created VARCHAR(32) NOT NULL,
 FOREIGN KEY (code) REFERENCES cases(code) ON DELETE CASCADE,
 FOREIGN KEY (user_id) REFERENCES users(id), FOREIGN KEY (type) REFERENCES types(id),
 INDEX idx_predictions_case(code,id)
) ENGINE=InnoDB;
INSERT IGNORE INTO types(id,name,area,default_deadline) VALUES
(0,'Licencia de funcionamiento','Desarrollo económico',15),
(1,'Constancia municipal','Mesa de partes',7),
(2,'Trámite de obras','Desarrollo urbano',20),
(3,'Reclamo de servicios','Servicios públicos',10),
(4,'Solicitud de información','Transparencia',10);

-- Al iniciar Python se crean la cuenta de demostración y los expedientes ficticios si la BD está vacía.
CREATE TABLE IF NOT EXISTS documents (id VARCHAR(40) PRIMARY KEY, code VARCHAR(40) NOT NULL, name VARCHAR(180) NOT NULL, content LONGBLOB NOT NULL, FOREIGN KEY(code) REFERENCES cases(code)) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS case_details (code VARCHAR(40) PRIMARY KEY, description TEXT NOT NULL, observations INT NOT NULL DEFAULT 0, resolved VARCHAR(32), FOREIGN KEY(code) REFERENCES cases(code)) ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS cv_records (id VARCHAR(40) PRIMARY KEY, name VARCHAR(180) NOT NULL, requirements TEXT NOT NULL, evidence TEXT NOT NULL, status VARCHAR(40) NOT NULL, content LONGBLOB NOT NULL, created VARCHAR(32) NOT NULL) ENGINE=InnoDB;
