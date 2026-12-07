-- ============================================================
-- College Management System (CMS ERP) -- MySQL / MariaDB schema
-- Version 1.0
-- All tables use InnoDB, utf8mb4, primary keys, foreign keys,
-- unique constraints, indexes and timestamps where appropriate.
-- ============================================================

CREATE DATABASE IF NOT EXISTS college_erp
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE college_erp;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS activities;
DROP TABLE IF EXISTS assignments;
DROP TABLE IF EXISTS complaints;
DROP TABLE IF EXISTS book_issues;
DROP TABLE IF EXISTS library_books;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS notices;
DROP TABLE IF EXISTS timetables;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS fees;
DROP TABLE IF EXISTS results;
DROP TABLE IF EXISTS exam_subjects;
DROP TABLE IF EXISTS examinations;
DROP TABLE IF EXISTS faculty_attendance;
DROP TABLE IF EXISTS attendance;
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS faculty_subjects;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS faculty;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS system_settings;

SET FOREIGN_KEY_CHECKS = 1;

-- ------------------------------------------------------------
-- Authentication & system
-- ------------------------------------------------------------
CREATE TABLE users (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    username      VARCHAR(60)  NOT NULL,
    email         VARCHAR(120) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role          ENUM('admin','faculty','student') NOT NULL,
    full_name     VARCHAR(120) NOT NULL,
    phone         VARCHAR(20)  NULL,
    status        ENUM('active','inactive') NOT NULL DEFAULT 'active',
    must_change_password TINYINT(1) NOT NULL DEFAULT 0,
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    last_login    DATETIME NULL,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_username (username),
    UNIQUE KEY uq_users_email (email),
    KEY idx_users_role (role),
    KEY idx_users_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE system_settings (
    setting_key   VARCHAR(80) NOT NULL,
    setting_value TEXT NULL,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (setting_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Academics
-- ------------------------------------------------------------
CREATE TABLE departments (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    code        VARCHAR(20) NOT NULL,
    name        VARCHAR(120) NOT NULL,
    hod_name    VARCHAR(120) NULL,
    description TEXT NULL,
    is_demo     TINYINT(1) NOT NULL DEFAULT 0,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_departments_code (code),
    KEY idx_departments_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE courses (
    id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
    code           VARCHAR(20) NOT NULL,
    name           VARCHAR(120) NOT NULL,
    degree_type    VARCHAR(40) NOT NULL DEFAULT 'Bachelor',
    duration_years TINYINT UNSIGNED NOT NULL DEFAULT 3,
    department_id  INT UNSIGNED NOT NULL,
    is_demo        TINYINT(1) NOT NULL DEFAULT 0,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_courses_code (code),
    KEY idx_courses_department (department_id),
    CONSTRAINT fk_courses_department FOREIGN KEY (department_id) REFERENCES departments(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE subjects (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    code          VARCHAR(20) NOT NULL,
    name          VARCHAR(120) NOT NULL,
    course_id     INT UNSIGNED NOT NULL,
    department_id INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    credits       TINYINT UNSIGNED NOT NULL DEFAULT 3,
    subject_type  ENUM('theory','practical','elective') NOT NULL DEFAULT 'theory',
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_subjects_code (code),
    KEY idx_subjects_course_sem (course_id, semester),
    KEY idx_subjects_department (department_id),
    CONSTRAINT fk_subjects_course FOREIGN KEY (course_id) REFERENCES courses(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_subjects_department FOREIGN KEY (department_id) REFERENCES departments(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- People
-- ------------------------------------------------------------
CREATE TABLE faculty (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    faculty_id    VARCHAR(20) NOT NULL,
    user_id       INT UNSIGNED NULL,
    first_name    VARCHAR(80) NOT NULL,
    last_name     VARCHAR(80) NOT NULL,
    email         VARCHAR(120) NOT NULL,
    phone         VARCHAR(20) NULL,
    gender        ENUM('male','female','other') NULL,
    date_of_birth DATE NULL,
    department_id INT UNSIGNED NOT NULL,
    designation   VARCHAR(80) NOT NULL DEFAULT 'Assistant Professor',
    qualification VARCHAR(120) NULL,
    join_date     DATE NULL,
    photo_path    VARCHAR(255) NULL,
    status        ENUM('active','inactive') NOT NULL DEFAULT 'active',
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_faculty_id (faculty_id),
    UNIQUE KEY uq_faculty_email (email),
    KEY idx_faculty_department (department_id),
    KEY idx_faculty_name (last_name, first_name),
    CONSTRAINT fk_faculty_user FOREIGN KEY (user_id) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_faculty_department FOREIGN KEY (department_id) REFERENCES departments(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE faculty_subjects (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    faculty_id    INT UNSIGNED NOT NULL,
    subject_id    INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_faculty_subject (faculty_id, subject_id, academic_year),
    KEY idx_fs_subject (subject_id),
    CONSTRAINT fk_fs_faculty FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_fs_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE students (
    id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id     VARCHAR(20) NOT NULL,
    user_id        INT UNSIGNED NULL,
    first_name     VARCHAR(80) NOT NULL,
    last_name      VARCHAR(80) NOT NULL,
    email          VARCHAR(120) NOT NULL,
    phone          VARCHAR(20) NULL,
    gender         ENUM('male','female','other') NULL,
    date_of_birth  DATE NULL,
    address        TEXT NULL,
    admission_date DATE NOT NULL,
    admission_type ENUM('regular','transfer','management') NOT NULL DEFAULT 'regular',
    department_id  INT UNSIGNED NOT NULL,
    course_id      INT UNSIGNED NOT NULL,
    semester       TINYINT UNSIGNED NOT NULL DEFAULT 1,
    academic_year  VARCHAR(20) NOT NULL,
    guardian_name  VARCHAR(120) NULL,
    guardian_phone VARCHAR(20) NULL,
    photo_path     VARCHAR(255) NULL,
    status         ENUM('active','inactive','graduated') NOT NULL DEFAULT 'active',
    is_demo        TINYINT(1) NOT NULL DEFAULT 0,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_student_id (student_id),
    UNIQUE KEY uq_students_email (email),
    KEY idx_students_department (department_id),
    KEY idx_students_course (course_id),
    KEY idx_students_semester (semester),
    KEY idx_students_name (last_name, first_name),
    CONSTRAINT fk_students_user FOREIGN KEY (user_id) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_students_department FOREIGN KEY (department_id) REFERENCES departments(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_students_course FOREIGN KEY (course_id) REFERENCES courses(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE enrollments (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id    INT UNSIGNED NOT NULL,
    course_id     INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    status        ENUM('enrolled','completed','dropped') NOT NULL DEFAULT 'enrolled',
    enrolled_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_enrollment (student_id, course_id, semester, academic_year),
    KEY idx_enrollments_course (course_id, semester),
    CONSTRAINT fk_enrollments_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_enrollments_course FOREIGN KEY (course_id) REFERENCES courses(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Attendance
-- ------------------------------------------------------------
CREATE TABLE attendance (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id    INT UNSIGNED NOT NULL,
    subject_id    INT UNSIGNED NOT NULL,
    faculty_id    INT UNSIGNED NULL,
    class_date    DATE NOT NULL,
    status        ENUM('present','absent','late') NOT NULL DEFAULT 'present',
    remarks       VARCHAR(255) NULL,
    marked_by     INT UNSIGNED NULL,
    marked_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    data_source   VARCHAR(40) NOT NULL DEFAULT 'official',
    PRIMARY KEY (id),
    UNIQUE KEY uq_attendance (student_id, subject_id, class_date),
    KEY idx_attendance_date (class_date),
    KEY idx_attendance_subject (subject_id, class_date),
    KEY idx_attendance_student (student_id, class_date),
    CONSTRAINT fk_attendance_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_attendance_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_attendance_faculty FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON UPDATE CASCADE ON DELETE SET NULL,
    CONSTRAINT fk_attendance_markedby FOREIGN KEY (marked_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE faculty_attendance (
    id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
    faculty_id   INT UNSIGNED NOT NULL,
    attendance_date DATE NOT NULL,
    status       ENUM('present','absent','leave','late') NOT NULL DEFAULT 'present',
    marked_by    INT UNSIGNED NULL,
    marked_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_demo      TINYINT(1) NOT NULL DEFAULT 0,
    data_source  VARCHAR(40) NOT NULL DEFAULT 'official',
    PRIMARY KEY (id),
    UNIQUE KEY uq_faculty_attendance (faculty_id, attendance_date),
    KEY idx_fac_att_date (attendance_date),
    CONSTRAINT fk_fac_att_faculty FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_fac_att_markedby FOREIGN KEY (marked_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Examinations & results
-- ------------------------------------------------------------
CREATE TABLE examinations (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    name          VARCHAR(120) NOT NULL,
    exam_type     ENUM('internal','midterm','semester','practical') NOT NULL,
    course_id     INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    start_date    DATE NOT NULL,
    end_date      DATE NOT NULL,
    description   TEXT NULL,
    status        ENUM('scheduled','ongoing','completed','published') NOT NULL DEFAULT 'scheduled',
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    data_source   VARCHAR(40) NOT NULL DEFAULT 'official',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_exams_course (course_id, semester),
    KEY idx_exams_dates (start_date, end_date),
    CONSTRAINT fk_exams_course FOREIGN KEY (course_id) REFERENCES courses(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE exam_subjects (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    exam_id     INT UNSIGNED NOT NULL,
    subject_id  INT UNSIGNED NOT NULL,
    exam_date   DATE NOT NULL,
    start_time  TIME NOT NULL DEFAULT '09:00:00',
    end_time    TIME NOT NULL DEFAULT '12:00:00',
    max_marks   DECIMAL(6,2) NOT NULL DEFAULT 100,
    data_source VARCHAR(40) NOT NULL DEFAULT 'official',
    PRIMARY KEY (id),
    UNIQUE KEY uq_exam_subject (exam_id, subject_id),
    KEY idx_es_date (exam_date),
    CONSTRAINT fk_es_exam FOREIGN KEY (exam_id) REFERENCES examinations(id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_es_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE results (
    id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id     INT UNSIGNED NOT NULL,
    subject_id     INT UNSIGNED NOT NULL,
    examination_id INT UNSIGNED NOT NULL,
    internal_marks DECIMAL(5,2) NOT NULL DEFAULT 0,
    external_marks DECIMAL(5,2) NOT NULL DEFAULT 0,
    total_marks    DECIMAL(6,2) NOT NULL DEFAULT 0,
    max_marks      DECIMAL(6,2) NOT NULL DEFAULT 100,
    percentage     DECIMAL(5,2) NOT NULL DEFAULT 0,
    grade          VARCHAR(4) NOT NULL DEFAULT 'F',
    status         ENUM('pass','fail') NOT NULL DEFAULT 'fail',
    published_at   DATETIME NULL,
    is_demo        TINYINT(1) NOT NULL DEFAULT 0,
    data_source    VARCHAR(40) NOT NULL DEFAULT 'official',
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_result (student_id, subject_id, examination_id),
    KEY idx_results_exam (examination_id),
    KEY idx_results_student (student_id),
    CONSTRAINT fk_results_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_results_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_results_exam FOREIGN KEY (examination_id) REFERENCES examinations(id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Fees & payments
-- ------------------------------------------------------------
CREATE TABLE fees (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id    INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    fee_type      VARCHAR(60) NOT NULL DEFAULT 'Tuition Fee',
    amount        DECIMAL(10,2) NOT NULL,
    paid_amount   DECIMAL(10,2) NOT NULL DEFAULT 0,
    due_date      DATE NOT NULL,
    status        ENUM('pending','partial','paid','overdue') NOT NULL DEFAULT 'pending',
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_fee (student_id, semester, academic_year, fee_type),
    KEY idx_fees_status (status),
    KEY idx_fees_due (due_date),
    CONSTRAINT fk_fees_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE payments (
    id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
    receipt_no   VARCHAR(30) NOT NULL,
    fee_id       INT UNSIGNED NOT NULL,
    student_id   INT UNSIGNED NOT NULL,
    amount       DECIMAL(10,2) NOT NULL,
    method       ENUM('cash','upi','bank_transfer') NOT NULL,
    reference_no VARCHAR(80) NULL,
    payment_date DATE NOT NULL,
    recorded_by  INT UNSIGNED NULL,
    notes        TEXT NULL,
    is_demo      TINYINT(1) NOT NULL DEFAULT 0,
    created_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_payments_receipt (receipt_no),
    KEY idx_payments_student (student_id),
    KEY idx_payments_date (payment_date),
    KEY idx_payments_method (method),
    CONSTRAINT fk_payments_fee FOREIGN KEY (fee_id) REFERENCES fees(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_payments_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_payments_recordedby FOREIGN KEY (recorded_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Timetable
-- ------------------------------------------------------------
CREATE TABLE timetables (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    course_id     INT UNSIGNED NOT NULL,
    department_id INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    academic_year VARCHAR(20) NOT NULL,
    day_of_week   ENUM('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday') NOT NULL,
    period        TINYINT UNSIGNED NOT NULL,
    start_time    TIME NOT NULL,
    end_time      TIME NOT NULL,
    subject_id    INT UNSIGNED NOT NULL,
    faculty_id    INT UNSIGNED NOT NULL,
    classroom     VARCHAR(40) NOT NULL,
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_class_slot (course_id, semester, academic_year, day_of_week, period),
    KEY idx_tt_faculty (faculty_id, day_of_week, period),
    KEY idx_tt_room (classroom, day_of_week, period),
    CONSTRAINT fk_tt_course FOREIGN KEY (course_id) REFERENCES courses(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_tt_department FOREIGN KEY (department_id) REFERENCES departments(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_tt_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_tt_faculty FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Communication
-- ------------------------------------------------------------
CREATE TABLE notices (
    id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
    title          VARCHAR(200) NOT NULL,
    category       ENUM('general','examination','holiday','event','academic') NOT NULL DEFAULT 'general',
    content        TEXT NOT NULL,
    attachment_path VARCHAR(255) NULL,
    published_at   DATETIME NOT NULL,
    expires_at     DATETIME NULL,
    audience       ENUM('all','students','faculty') NOT NULL DEFAULT 'all',
    status         ENUM('draft','published','archived') NOT NULL DEFAULT 'published',
    created_by     INT UNSIGNED NULL,
    is_demo        TINYINT(1) NOT NULL DEFAULT 0,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_notices_published (published_at),
    KEY idx_notices_status (status),
    CONSTRAINT fk_notices_author FOREIGN KEY (created_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE events (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    title       VARCHAR(200) NOT NULL,
    description TEXT NULL,
    category    ENUM('academic','cultural','sports','workshop','holiday') NOT NULL DEFAULT 'academic',
    event_date  DATE NOT NULL,
    end_date    DATE NULL,
    start_time  TIME NULL,
    venue       VARCHAR(120) NULL,
    organizer   VARCHAR(120) NULL,
    status      ENUM('scheduled','ongoing','completed','cancelled') NOT NULL DEFAULT 'scheduled',
    created_by  INT UNSIGNED NULL,
    is_demo     TINYINT(1) NOT NULL DEFAULT 0,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_events_date (event_date),
    KEY idx_events_status (status),
    CONSTRAINT fk_events_author FOREIGN KEY (created_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Library
-- ------------------------------------------------------------
CREATE TABLE library_books (
    id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
    isbn           VARCHAR(30) NULL,
    title          VARCHAR(200) NOT NULL,
    author         VARCHAR(120) NOT NULL,
    publisher      VARCHAR(120) NULL,
    category       VARCHAR(80) NULL,
    quantity       INT UNSIGNED NOT NULL DEFAULT 1,
    available      INT UNSIGNED NOT NULL DEFAULT 1,
    shelf_location VARCHAR(40) NULL,
    is_demo        TINYINT(1) NOT NULL DEFAULT 0,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_books_isbn (isbn),
    KEY idx_books_title (title),
    KEY idx_books_category (category)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE book_issues (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    book_id     INT UNSIGNED NOT NULL,
    student_id  INT UNSIGNED NOT NULL,
    issue_date  DATE NOT NULL,
    due_date    DATE NOT NULL,
    return_date DATE NULL,
    fine_amount DECIMAL(8,2) NOT NULL DEFAULT 0,
    status      ENUM('issued','returned','lost') NOT NULL DEFAULT 'issued',
    issued_by   INT UNSIGNED NULL,
    remarks     TEXT NULL,
    is_demo     TINYINT(1) NOT NULL DEFAULT 0,
    data_source VARCHAR(40) NOT NULL DEFAULT 'official',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_issues_book (book_id),
    KEY idx_issues_student (student_id),
    KEY idx_issues_status (status),
    CONSTRAINT fk_issues_book FOREIGN KEY (book_id) REFERENCES library_books(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_issues_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_issues_by FOREIGN KEY (issued_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- Student services
-- ------------------------------------------------------------
CREATE TABLE complaints (
    id             INT UNSIGNED NOT NULL AUTO_INCREMENT,
    student_id     INT UNSIGNED NOT NULL,
    category       ENUM('academic','hostel','library','fees','faculty','other') NOT NULL DEFAULT 'other',
    subject        VARCHAR(200) NOT NULL,
    description    TEXT NOT NULL,
    priority       ENUM('low','medium','high') NOT NULL DEFAULT 'medium',
    status         ENUM('open','in_progress','resolved','closed') NOT NULL DEFAULT 'open',
    admin_response TEXT NULL,
    resolved_at    DATETIME NULL,
    is_demo        TINYINT(1) NOT NULL DEFAULT 0,
    created_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_complaints_student (student_id),
    KEY idx_complaints_status (status),
    CONSTRAINT fk_complaints_student FOREIGN KEY (student_id) REFERENCES students(id) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE assignments (
    id            INT UNSIGNED NOT NULL AUTO_INCREMENT,
    title         VARCHAR(200) NOT NULL,
    description   TEXT NULL,
    subject_id    INT UNSIGNED NOT NULL,
    faculty_id    INT UNSIGNED NOT NULL,
    course_id     INT UNSIGNED NOT NULL,
    semester      TINYINT UNSIGNED NOT NULL,
    due_date      DATE NOT NULL,
    max_marks     DECIMAL(6,2) NOT NULL DEFAULT 100,
    attachment_path VARCHAR(255) NULL,
    status        ENUM('draft','published','closed') NOT NULL DEFAULT 'published',
    is_demo       TINYINT(1) NOT NULL DEFAULT 0,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_assignments_subject (subject_id),
    KEY idx_assignments_due (due_date),
    CONSTRAINT fk_assignments_subject FOREIGN KEY (subject_id) REFERENCES subjects(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_assignments_faculty FOREIGN KEY (faculty_id) REFERENCES faculty(id) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT fk_assignments_course FOREIGN KEY (course_id) REFERENCES courses(id) ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE activities (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    user_id     INT UNSIGNED NULL,
    user_name   VARCHAR(120) NULL,
    action      VARCHAR(120) NOT NULL,
    module      VARCHAR(60) NOT NULL,
    description TEXT NULL,
    ip_address  VARCHAR(45) NULL,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_activities_created (created_at),
    KEY idx_activities_user (user_id),
    CONSTRAINT fk_activities_user FOREIGN KEY (user_id) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Default settings
INSERT INTO system_settings (setting_key, setting_value) VALUES
 ('college_name', 'Northbridge Institute of Technology'),
 ('college_short_name', 'NIT College'),
 ('college_address', 'University Campus, Sector 12, NH-24, Ghaziabad, Uttar Pradesh 201009'),
 ('college_phone', '+91 120 456 7800'),
 ('college_email', 'office@northbridge.edu.in'),
 ('academic_year', '2026-27'),
 ('current_semester', 'Odd'),
 ('currency', 'INR'),
 ('session_start', '2026-07-01');
