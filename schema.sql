-- Reference schema (the app creates these tables automatically via SQLAlchemy).
CREATE TABLE IF NOT EXISTS user (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role VARCHAR(10) NOT NULL DEFAULT 'student'
);
CREATE TABLE IF NOT EXISTS course (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  faculty VARCHAR(100) NOT NULL
);
CREATE TABLE IF NOT EXISTS feedback (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  course_id INT NOT NULL,
  teaching INT NOT NULL, content INT NOT NULL,
  interaction INT NOT NULL, overall INT NOT NULL,
  comments VARCHAR(500),
  created_at DATETIME,
  UNIQUE (user_id, course_id),
  FOREIGN KEY (user_id) REFERENCES user(id),
  FOREIGN KEY (course_id) REFERENCES course(id) ON DELETE CASCADE
);
