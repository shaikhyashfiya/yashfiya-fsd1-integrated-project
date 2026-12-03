-- Student Academic Performance & Attendance Database (DBMS Component)
CREATE TABLE STUDENTS (
  student_id INT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  department VARCHAR(20) NOT NULL,
  semester INT NOT NULL,
  study_hours_wk DECIMAL(4,1) NOT NULL,
  email VARCHAR(120) UNIQUE NOT NULL
);

CREATE TABLE COURSES (
  course_id VARCHAR(15) PRIMARY KEY,
  course_name VARCHAR(100) NOT NULL,
  credits INT NOT NULL,
  faculty_name VARCHAR(100) NOT NULL
);

CREATE TABLE ENROLLMENTS (
  enrollment_id INT PRIMARY KEY,
  student_id INT NOT NULL,
  course_id VARCHAR(15) NOT NULL,
  academic_year VARCHAR(15) NOT NULL,
  attendance_pct DECIMAL(5,2) NOT NULL,
  FOREIGN KEY (student_id) REFERENCES STUDENTS(student_id),
  FOREIGN KEY (course_id) REFERENCES COURSES(course_id)
);

CREATE TABLE ASSESSMENTS (
  assessment_id INT PRIMARY KEY,
  enrollment_id INT UNIQUE NOT NULL,
  internal_marks INT CHECK (internal_marks BETWEEN 0 AND 40),
  external_marks INT CHECK (external_marks BETWEEN 0 AND 60),
  final_grade VARCHAR(5) NOT NULL,
  FOREIGN KEY (enrollment_id) REFERENCES ENROLLMENTS(enrollment_id)
);
