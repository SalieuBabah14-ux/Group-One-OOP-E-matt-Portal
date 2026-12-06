-- ============================================================================
-- E-MATT COMPUTER TRAINING SCHOOL MANAGEMENT SYSTEM
-- PostgreSQL 3NF Normalized Relational Schema (16 Core Tables)
-- Currency Standard: Sierra Leone Leone (SLE)
-- ============================================================================

DROP SCHEMA IF EXISTS public CASCADE;
CREATE SCHEMA public;
GRANT ALL ON SCHEMA public TO postgres;
GRANT ALL ON SCHEMA public TO public;

-- 1. ROLES (RBAC permissions)
CREATE TABLE roles (
    role_id SERIAL PRIMARY KEY,
    role_name VARCHAR(40) NOT NULL UNIQUE,
    description TEXT NOT NULL,
    permissions JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. USERS (Administrator-managed login accounts)
CREATE TABLE users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(60) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role_id INT NOT NULL REFERENCES roles(role_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    last_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. STUDENTS (Normalized learner profile)
CREATE TABLE students (
    student_id SERIAL PRIMARY KEY,
    student_code VARCHAR(25) NOT NULL UNIQUE,
    user_id INT UNIQUE REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE SET NULL,
    full_name VARCHAR(120) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(15) NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    phone VARCHAR(30) NOT NULL,
    email VARCHAR(120) UNIQUE,
    address TEXT NOT NULL,
    photo_path TEXT,
    registration_date DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'Active' CHECK (status IN ('Active', 'Graduated', 'Suspended', 'Withdrawn')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 4. STAFF (Instructors, Registrars, Accountants, Admin staff)
CREATE TABLE staff (
    staff_id SERIAL PRIMARY KEY,
    staff_code VARCHAR(25) NOT NULL UNIQUE,
    user_id INT UNIQUE REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE SET NULL,
    full_name VARCHAR(120) NOT NULL,
    gender VARCHAR(15) NOT NULL CHECK (gender IN ('Male', 'Female', 'Other')),
    phone VARCHAR(30) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    department VARCHAR(60) NOT NULL,
    job_title VARCHAR(80) NOT NULL,
    specialization VARCHAR(120),
    base_salary NUMERIC(12, 2) NOT NULL DEFAULT 0.00 CHECK (base_salary >= 0),
    hire_date DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'Active' CHECK (status IN ('Active', 'On Leave', 'Inactive')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. COURSES (Basic & Advanced Computer Skills Programmes)
CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_code VARCHAR(20) NOT NULL UNIQUE,
    course_name VARCHAR(120) NOT NULL UNIQUE,
    category VARCHAR(30) NOT NULL CHECK (category IN ('Basic Computer Skills', 'Advanced Computer Skills')),
    duration_weeks INT NOT NULL CHECK (duration_weeks > 0),
    tuition_fee NUMERIC(12, 2) NOT NULL CHECK (tuition_fee >= 0),
    instructor_id INT REFERENCES staff(staff_id) ON UPDATE CASCADE ON DELETE SET NULL,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. ENROLLMENTS (Associative entity resolving M:N between students & courses)
CREATE TABLE enrollments (
    enrollment_id SERIAL PRIMARY KEY,
    student_id INT NOT NULL REFERENCES students(student_id) ON UPDATE CASCADE ON DELETE CASCADE,
    course_id INT NOT NULL REFERENCES courses(course_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    enrollment_date DATE NOT NULL DEFAULT CURRENT_DATE,
    completion_status VARCHAR(20) NOT NULL DEFAULT 'In Progress'
        CHECK (completion_status IN ('In Progress', 'Completed', 'Dropped')),
    UNIQUE (student_id, course_id)
);

-- 7. ATTENDANCE (Daily session attendance per enrollment)
CREATE TABLE attendance (
    attendance_id SERIAL PRIMARY KEY,
    enrollment_id INT NOT NULL REFERENCES enrollments(enrollment_id) ON UPDATE CASCADE ON DELETE CASCADE,
    session_date DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(15) NOT NULL CHECK (status IN ('Present', 'Absent', 'Late', 'Excused')),
    remarks VARCHAR(200),
    recorded_by INT REFERENCES staff(staff_id) ON UPDATE CASCADE ON DELETE SET NULL,
    UNIQUE (enrollment_id, session_date)
);

-- 8. ASSESSMENTS (Course tests, practicals, and final exams)
CREATE TABLE assessments (
    assessment_id SERIAL PRIMARY KEY,
    course_id INT NOT NULL REFERENCES courses(course_id) ON UPDATE CASCADE ON DELETE CASCADE,
    title VARCHAR(100) NOT NULL,
    assessment_type VARCHAR(30) NOT NULL CHECK (assessment_type IN ('Quiz', 'Practical', 'Midterm', 'Final Exam')),
    max_score NUMERIC(6, 2) NOT NULL DEFAULT 100.00 CHECK (max_score > 0),
    weight_percent NUMERIC(5, 2) NOT NULL DEFAULT 100.00 CHECK (weight_percent > 0 AND weight_percent <= 100),
    assessment_date DATE NOT NULL DEFAULT CURRENT_DATE
);

-- 9. RESULTS (Student scores per assessment)
CREATE TABLE results (
    result_id SERIAL PRIMARY KEY,
    enrollment_id INT NOT NULL REFERENCES enrollments(enrollment_id) ON UPDATE CASCADE ON DELETE CASCADE,
    assessment_id INT NOT NULL REFERENCES assessments(assessment_id) ON UPDATE CASCADE ON DELETE CASCADE,
    score_obtained NUMERIC(6, 2) NOT NULL CHECK (score_obtained >= 0),
    grade_letter VARCHAR(5) NOT NULL,
    remarks VARCHAR(200),
    graded_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (enrollment_id, assessment_id)
);

-- 10. INVOICES (Tuition & fee billing in SLE)
CREATE TABLE invoices (
    invoice_id SERIAL PRIMARY KEY,
    invoice_number VARCHAR(30) NOT NULL UNIQUE,
    student_id INT NOT NULL REFERENCES students(student_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    enrollment_id INT UNIQUE REFERENCES enrollments(enrollment_id) ON UPDATE CASCADE ON DELETE SET NULL,
    total_amount NUMERIC(12, 2) NOT NULL CHECK (total_amount >= 0),
    amount_paid NUMERIC(12, 2) NOT NULL DEFAULT 0.00 CHECK (amount_paid >= 0),
    balance_due NUMERIC(12, 2) NOT NULL CHECK (balance_due >= 0),
    due_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Pending' CHECK (status IN ('Pending', 'Partial', 'Paid', 'Overdue')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 11. PAYMENTS (Individual SLE payment transactions)
CREATE TABLE payments (
    payment_id SERIAL PRIMARY KEY,
    receipt_number VARCHAR(30) NOT NULL UNIQUE,
    invoice_id INT NOT NULL REFERENCES invoices(invoice_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    payment_method VARCHAR(30) NOT NULL CHECK (payment_method IN ('Cash', 'Bank Transfer', 'Orange Money', 'Afrimoney', 'Card')),
    payment_date TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    received_by INT REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE SET NULL,
    notes VARCHAR(255)
);

-- 12. SERVICES (Commercial computer business & ICT service catalog)
CREATE TABLE services (
    service_id SERIAL PRIMARY KEY,
    service_code VARCHAR(20) NOT NULL UNIQUE,
    service_name VARCHAR(120) NOT NULL UNIQUE,
    category VARCHAR(60) NOT NULL,
    unit_price NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

-- 13. SERVICE_ORDERS (Commercial customer requests & revenue tracking)
CREATE TABLE service_orders (
    order_id SERIAL PRIMARY KEY,
    order_number VARCHAR(30) NOT NULL UNIQUE,
    service_id INT NOT NULL REFERENCES services(service_id) ON UPDATE CASCADE ON DELETE RESTRICT,
    customer_name VARCHAR(120) NOT NULL,
    customer_phone VARCHAR(30),
    quantity INT NOT NULL DEFAULT 1 CHECK (quantity > 0),
    total_price NUMERIC(12, 2) NOT NULL CHECK (total_price >= 0),
    payment_status VARCHAR(20) NOT NULL DEFAULT 'Unpaid' CHECK (payment_status IN ('Unpaid', 'Paid')),
    order_status VARCHAR(25) NOT NULL DEFAULT 'Pending' CHECK (order_status IN ('Pending', 'In Progress', 'Completed', 'Delivered')),
    handled_by INT REFERENCES staff(staff_id) ON UPDATE CASCADE ON DELETE SET NULL,
    order_date TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 14. EXPENSES (School & ICT center operational expenses in SLE)
CREATE TABLE expenses (
    expense_id SERIAL PRIMARY KEY,
    category VARCHAR(60) NOT NULL,
    description TEXT NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    expense_date DATE NOT NULL DEFAULT CURRENT_DATE,
    recorded_by INT REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE SET NULL
);

-- 15. NOTIFICATIONS (System alerts for roles and users)
CREATE TABLE notifications (
    notification_id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE CASCADE,
    title VARCHAR(120) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 16. AUDIT_LOGS (Immutable security & data mutation trail)
CREATE TABLE audit_logs (
    log_id BIGSERIAL PRIMARY KEY,
    user_id INT REFERENCES users(user_id) ON UPDATE CASCADE ON DELETE SET NULL,
    action VARCHAR(50) NOT NULL,
    table_name VARCHAR(60) NOT NULL,
    record_id VARCHAR(50),
    details JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ============================================================================
-- PERFORMANCE INDEXES
-- ============================================================================
CREATE INDEX idx_users_role_id ON users(role_id);
CREATE INDEX idx_students_name ON students(full_name);
CREATE INDEX idx_students_status ON students(status);
CREATE INDEX idx_enrollments_student ON enrollments(student_id);
CREATE INDEX idx_enrollments_course ON enrollments(course_id);
CREATE INDEX idx_attendance_enrollment_date ON attendance(enrollment_id, session_date);
CREATE INDEX idx_results_enrollment ON results(enrollment_id);
CREATE INDEX idx_invoices_student_status ON invoices(student_id, status);
CREATE INDEX idx_payments_invoice ON payments(invoice_id);
CREATE INDEX idx_service_orders_status ON service_orders(order_status, payment_status);
CREATE INDEX idx_audit_logs_table_created ON audit_logs(table_name, created_at DESC);
