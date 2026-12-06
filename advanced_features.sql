-- ============================================================================
-- E-MATT ADVANCED POSTGRESQL FEATURES (15 Marks Component)
-- Stored Functions, Stored Procedures, Triggers, and Reporting Views
-- ============================================================================

-- 1. FUNCTION: Compute letter grade automatically from score and max_score
CREATE OR REPLACE FUNCTION fn_calculate_grade(p_score NUMERIC, p_max NUMERIC)
RETURNS VARCHAR(5)
LANGUAGE plpgsql
AS $$
DECLARE
    pct NUMERIC;
BEGIN
    IF p_max <= 0 THEN
        RETURN 'N/A';
    END IF;
    pct := (p_score / p_max) * 100.0;
    IF pct >= 80 THEN RETURN 'A';
    ELSIF pct >= 70 THEN RETURN 'B';
    ELSIF pct >= 60 THEN RETURN 'C';
    ELSIF pct >= 50 THEN RETURN 'D';
    ELSE RETURN 'F';
    END IF;
END;
$$;

-- 2. TRIGGER FUNCTION: Auto-assign grade_letter before inserting/updating results
CREATE OR REPLACE FUNCTION trg_set_result_grade()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_max NUMERIC;
BEGIN
    SELECT max_score INTO v_max FROM assessments WHERE assessment_id = NEW.assessment_id;
    IF v_max IS NULL THEN
        RAISE EXCEPTION 'Invalid assessment_id %', NEW.assessment_id;
    END IF;
    IF NEW.score_obtained > v_max THEN
        RAISE EXCEPTION 'Score (%) cannot exceed max_score (%)', NEW.score_obtained, v_max;
    END IF;
    NEW.grade_letter := fn_calculate_grade(NEW.score_obtained, v_max);
    NEW.graded_at := NOW();
    RETURN NEW;
END;
$$;

CREATE TRIGGER before_result_upsert
BEFORE INSERT OR UPDATE ON results
FOR EACH ROW
EXECUTE FUNCTION trg_set_result_grade();

-- 3. TRIGGER FUNCTION: Automatically generate tuition invoice upon course enrollment
CREATE OR REPLACE FUNCTION trg_create_enrollment_invoice()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_fee NUMERIC(12, 2);
    v_inv_no VARCHAR(30);
BEGIN
    SELECT tuition_fee INTO v_fee FROM courses WHERE course_id = NEW.course_id;
    v_inv_no := 'INV-' || TO_CHAR(NOW(), 'YYYYMMDD') || '-' || LPAD(NEW.enrollment_id::TEXT, 4, '0');

    INSERT INTO invoices (
        invoice_number, student_id, enrollment_id, total_amount, amount_paid, balance_due, due_date, status
    ) VALUES (
        v_inv_no, NEW.student_id, NEW.enrollment_id, COALESCE(v_fee, 0), 0.00, COALESCE(v_fee, 0),
        CURRENT_DATE + INTERVAL '30 days',
        CASE WHEN COALESCE(v_fee, 0) = 0 THEN 'Paid' ELSE 'Pending' END
    );

    INSERT INTO audit_logs (action, table_name, record_id, details)
    VALUES ('AUTO_INVOICE', 'invoices', v_inv_no, jsonb_build_object('enrollment_id', NEW.enrollment_id, 'amount_sle', v_fee));

    RETURN NEW;
END;
$$;

CREATE TRIGGER after_enrollment_insert
AFTER INSERT ON enrollments
FOR EACH ROW
EXECUTE FUNCTION trg_create_enrollment_invoice();

-- 4. STORED PROCEDURE: Record payment in SLE, update invoice balance & status, log audit
CREATE OR REPLACE PROCEDURE sp_record_payment(
    p_invoice_id INT,
    p_amount NUMERIC(12, 2),
    p_method VARCHAR(30),
    p_received_by INT,
    p_notes VARCHAR(255) DEFAULT NULL
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_balance NUMERIC(12, 2);
    v_receipt VARCHAR(30);
BEGIN
    SELECT balance_due INTO v_balance FROM invoices WHERE invoice_id = p_invoice_id FOR UPDATE;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Invoice ID % does not exist.', p_invoice_id;
    END IF;
    IF p_amount <= 0 OR p_amount > v_balance THEN
        RAISE EXCEPTION 'Payment amount (SLE %) must be between 0.01 and current balance (SLE %).', p_amount, v_balance;
    END IF;

    v_receipt := 'RCP-' || TO_CHAR(NOW(), 'YYYYMMDDHH24MISS') || '-' || p_invoice_id;

    INSERT INTO payments (receipt_number, invoice_id, amount, payment_method, received_by, notes)
    VALUES (v_receipt, p_invoice_id, p_amount, p_method, p_received_by, p_notes);

    UPDATE invoices
    SET amount_paid = amount_paid + p_amount,
        balance_due = balance_due - p_amount,
        status = CASE
            WHEN (balance_due - p_amount) <= 0 THEN 'Paid'
            ELSE 'Partial'
        END
    WHERE invoice_id = p_invoice_id;

    INSERT INTO audit_logs (user_id, action, table_name, record_id, details)
    VALUES (p_received_by, 'RECORD_PAYMENT', 'payments', v_receipt,
            jsonb_build_object('invoice_id', p_invoice_id, 'amount_sle', p_amount, 'method', p_method));
END;
$$;

-- 5. TRIGGER FUNCTION: Auto-calculate service_orders.total_price from services.unit_price * quantity
CREATE OR REPLACE FUNCTION trg_calc_service_order_total()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_unit NUMERIC(12, 2);
BEGIN
    SELECT unit_price INTO v_unit FROM services WHERE service_id = NEW.service_id;
    NEW.total_price := COALESCE(v_unit, 0) * NEW.quantity;
    RETURN NEW;
END;
$$;

CREATE TRIGGER before_service_order_upsert
BEFORE INSERT OR UPDATE OF service_id, quantity ON service_orders
FOR EACH ROW
EXECUTE FUNCTION trg_calc_service_order_total();

-- 6. TRIGGER FUNCTION: Audit trail on student creation/update/delete
CREATE OR REPLACE FUNCTION trg_audit_students()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO audit_logs (action, table_name, record_id, details)
        VALUES ('INSERT', 'students', NEW.student_code, jsonb_build_object('full_name', NEW.full_name));
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO audit_logs (action, table_name, record_id, details)
        VALUES ('UPDATE', 'students', NEW.student_code, jsonb_build_object('status', NEW.status));
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO audit_logs (action, table_name, record_id, details)
        VALUES ('DELETE', 'students', OLD.student_code, jsonb_build_object('full_name', OLD.full_name));
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$;

CREATE TRIGGER after_student_mutation
AFTER INSERT OR UPDATE OR DELETE ON students
FOR EACH ROW
EXECUTE FUNCTION trg_audit_students();

-- 7. VIEWS: Reporting & Dashboard Summaries
CREATE OR REPLACE VIEW vw_student_academic_summary AS
SELECT
    s.student_id,
    s.student_code,
    s.full_name,
    s.status AS student_status,
    c.course_code,
    c.course_name,
    c.category,
    e.enrollment_id,
    e.completion_status,
    COALESCE(ROUND(AVG(
        CASE a.status
            WHEN 'Present' THEN 100
            WHEN 'Late' THEN 75
            WHEN 'Excused' THEN 100
            ELSE 0
        END
    ), 1), 100.0) AS attendance_rate_pct,
    COALESCE(ROUND(AVG((r.score_obtained / NULLIF(asm.max_score, 0)) * 100), 1), 0.0) AS average_score_pct
FROM students s
JOIN enrollments e ON e.student_id = s.student_id
JOIN courses c ON c.course_id = e.course_id
LEFT JOIN attendance a ON a.enrollment_id = e.enrollment_id
LEFT JOIN results r ON r.enrollment_id = e.enrollment_id
LEFT JOIN assessments asm ON asm.assessment_id = r.assessment_id
GROUP BY s.student_id, s.student_code, s.full_name, s.status, c.course_code, c.course_name, c.category, e.enrollment_id, e.completion_status;

CREATE OR REPLACE VIEW vw_financial_overview AS
SELECT
    (SELECT COALESCE(SUM(amount_paid), 0.00) FROM invoices) AS total_tuition_collected_sle,
    (SELECT COALESCE(SUM(balance_due), 0.00) FROM invoices WHERE status IN ('Pending', 'Partial', 'Overdue')) AS total_pending_fees_sle,
    (SELECT COALESCE(SUM(total_price), 0.00) FROM service_orders WHERE payment_status = 'Paid') AS total_service_revenue_sle,
    (SELECT COALESCE(SUM(amount), 0.00) FROM expenses) AS total_expenses_sle;
