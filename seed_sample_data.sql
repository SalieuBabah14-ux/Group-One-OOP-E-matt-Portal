-- ============================================================================
-- E-MATT INITIAL SEED DATA (Roles, Admin Account, Courses, Services, Demo Data)
-- Default Password for all seeded accounts: Admin@123
-- ============================================================================

INSERT INTO roles (role_name, description, permissions) VALUES
('Administrator', 'Full system control, user provisioning, settings, and audit logs', '{"all": true}'::jsonb),
('Registrar', 'Student registration, course enrolments, and admissions', '{"students": true, "courses": true, "registration": true, "reports": true}'::jsonb),
('Instructor', 'Course delivery, attendance tracking, and assessment grading', '{"courses": true, "attendance_results": true, "reports": true}'::jsonb),
('Accountant', 'Fee invoices, SLE payments, commercial service billing, and expenses', '{"payments": true, "services": true, "reports": true}'::jsonb),
('Student', 'Personal profile, enrolled courses, attendance, results, and fee status', '{"student_portal": true}'::jsonb);

-- SHA-256 salted hash for 'Admin@123' matching AuthenticationManager
INSERT INTO users (username, email, password_hash, role_id) VALUES
('admin', 'admin@ematt.edu.sl', 'ematt_salt$240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 1),
('registrar', 'registrar@ematt.edu.sl', 'ematt_salt$240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 2),
('instructor', 'instructor@ematt.edu.sl', 'ematt_salt$240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 3),
('accountant', 'accountant@ematt.edu.sl', 'ematt_salt$240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 4),
('student1', 'aminata.kamara@ematt.edu.sl', 'ematt_salt$240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 5);

INSERT INTO staff (staff_code, user_id, full_name, gender, phone, email, department, job_title, specialization, base_salary) VALUES
('STF-001', 1, 'Ibrahim Sorie Koroma', 'Male', '+232 76 550 101', 'admin@ematt.edu.sl', 'Administration', 'System Administrator', 'IT Infrastructure & Databases', 4500.00),
('STF-002', 2, 'Mariama Conteh', 'Female', '+232 77 550 102', 'registrar@ematt.edu.sl', 'Admissions', 'Senior Registrar', 'Academic Records', 3500.00),
('STF-003', 3, 'Mohamed Lamin Bangura', 'Male', '+232 78 550 103', 'instructor@ematt.edu.sl', 'ICT Faculty', 'Lead ICT Instructor', 'Programming, Networking & Databases', 3800.00),
('STF-004', 4, 'Fatmata Sesay', 'Female', '+232 79 550 104', 'accountant@ematt.edu.sl', 'Finance', 'School Accountant', 'Financial Management', 3600.00);

-- Official Basic & Advanced Computer Skills Programmes (Tuition in SLE)
INSERT INTO courses (course_code, course_name, category, duration_weeks, tuition_fee, instructor_id, description) VALUES
('BCS-101', 'Computer Fundamentals', 'Basic Computer Skills', 4, 650.00, 3, 'Hardware basics, Windows OS, file management, and digital literacy.'),
('BCS-102', 'Microsoft Word', 'Basic Computer Skills', 4, 600.00, 3, 'Professional document formatting, mail merge, tables, and reports.'),
('BCS-103', 'Microsoft Excel', 'Basic Computer Skills', 6, 750.00, 3, 'Spreadsheets, formulas, pivot tables, charts, and business data analysis.'),
('BCS-104', 'Microsoft PowerPoint', 'Basic Computer Skills', 3, 550.00, 3, 'Slide design, animations, and executive presentation delivery.'),
('BCS-105', 'Internet and Email', 'Basic Computer Skills', 2, 450.00, 3, 'Web navigation, cloud tools, professional email etiquette, and online safety.'),
('BCS-106', 'Typing Skills', 'Basic Computer Skills', 4, 400.00, 3, 'Touch typing speed and accuracy training for office productivity.'),
('ACS-201', 'Graphic Design', 'Advanced Computer Skills', 8, 1400.00, 3, 'Brand identity, Adobe Photoshop/Illustrator, flyers, and print layouts.'),
('ACS-202', 'Web Development', 'Advanced Computer Skills', 12, 2200.00, 3, 'HTML5, CSS3, JavaScript, and responsive full-stack web design.'),
('ACS-203', 'Database Management', 'Advanced Computer Skills', 10, 2000.00, 3, 'Relational modeling, 3NF normalization, SQL, and PostgreSQL administration.'),
('ACS-204', 'Programming', 'Advanced Computer Skills', 12, 2400.00, 3, 'Python programming, Object-Oriented Design, and desktop GUI apps.'),
('ACS-205', 'Networking', 'Advanced Computer Skills', 10, 2100.00, 3, 'LAN/WAN setup, IP addressing, routing, switching, and network security.'),
('ACS-206', 'Computer Maintenance', 'Advanced Computer Skills', 8, 1600.00, 3, 'PC assembly, diagnostics, OS installation, and hardware troubleshooting.');

-- Official Commercial Computer Services (Prices in SLE)
INSERT INTO services (service_code, service_name, category, unit_price, description) VALUES
('SRV-01', 'Graphic Design and Branding', 'Creative Studio', 350.00, 'Logos, flyers, banners, business cards, and corporate branding.'),
('SRV-02', 'Printing, Photocopying and Scanning', 'Document Center', 5.00, 'High-speed color/mono printing, bulk photocopying, and HD scanning.'),
('SRV-03', 'CV and Document Preparation', 'Document Center', 80.00, 'Professional CV formatting, typing, binding, and official letters.'),
('SRV-04', 'Software Installation', 'Technical Support', 120.00, 'OS setup, productivity suites, antivirus, and driver configuration.'),
('SRV-05', 'Computer Repairs and Maintenance', 'Technical Support', 250.00, 'Laptop/desktop hardware diagnostics, screen/keyboard replacement, servicing.'),
('SRV-06', 'Website Development', 'Software Engineering', 3500.00, 'Custom business and institutional websites with responsive UI.'),
('SRV-07', 'Database Development', 'Software Engineering', 4000.00, 'Custom PostgreSQL/Access relational databases and reporting systems.'),
('SRV-08', 'Computer Accessories and Sales', 'Retail', 180.00, 'Flash drives, keyboards, mice, headsets, cables, and chargers.'),
('SRV-09', 'ICT Consultancy and Training Services', 'Advisory', 1500.00, 'Corporate ICT audits, staff workshops, and network setup.');

-- Sample Students
INSERT INTO students (student_code, user_id, full_name, date_of_birth, gender, phone, email, address, status) VALUES
('EMT-2026-001', 5, 'Aminata Kamara', '2003-05-14', 'Female', '+232 76 111 222', 'aminata.kamara@ematt.edu.sl', '14 Wilkinson Road, Freetown', 'Active'),
('EMT-2026-002', NULL, 'Samuel Brima Turay', '2001-11-22', 'Male', '+232 77 333 444', 'samuel.turay@ematt.edu.sl', '28 Kissy Road, Freetown', 'Active'),
('EMT-2026-003', NULL, 'Isatu Zainab Mansaray', '2004-02-09', 'Female', '+232 78 555 666', 'isatu.mansaray@ematt.edu.sl', '7 Lumley Beach Road, Freetown', 'Graduated');

-- Sample Enrollments (auto-generates invoices via trigger)
INSERT INTO enrollments (student_id, course_id, completion_status) VALUES
(1, 9, 'In Progress'),
(2, 10, 'In Progress'),
(3, 3, 'Completed');

-- Record initial payment via stored procedure
CALL sp_record_payment(1, 1200.00, 'Orange Money', 4, 'First installment tuition payment');
CALL sp_record_payment(3, 750.00, 'Cash', 4, 'Full payment on registration');

-- Sample Assessments & Results (auto-calculates grade via trigger)
INSERT INTO assessments (course_id, title, assessment_type, max_score, weight_percent) VALUES
(9, '3NF Schema Design Lab', 'Practical', 100.00, 50.00),
(10, 'Python OOP Midterm', 'Midterm', 100.00, 50.00);

INSERT INTO results (enrollment_id, assessment_id, score_obtained, remarks) VALUES
(1, 1, 86.50, 'Strong relational modeling and SQL constraints'),
(2, 2, 74.00, 'Good inheritance hierarchy implementation');

-- Sample Attendance
INSERT INTO attendance (enrollment_id, session_date, status, remarks, recorded_by) VALUES
(1, CURRENT_DATE, 'Present', 'On time', 3),
(2, CURRENT_DATE, 'Present', 'Completed lab exercise', 3);

-- Sample Service Orders (auto-calculates total_price via trigger)
INSERT INTO service_orders (order_number, service_id, customer_name, customer_phone, quantity, total_price, payment_status, order_status, handled_by) VALUES
('ORD-2026-001', 1, 'Kania Progressive Union', '+232 76 900 111', 2, 0, 'Paid', 'Completed', 3),
('ORD-2026-002', 5, 'Freetown Community Clinic', '+232 77 800 222', 1, 0, 'Unpaid', 'In Progress', 3);

-- Sample Expenses
INSERT INTO expenses (category, description, amount, recorded_by) VALUES
('Utilities & Internet', 'Fiber internet monthly subscription', 950.00, 4),
('Lab Supplies', 'A4 printing paper reams and toner cartridge', 620.00, 4);
