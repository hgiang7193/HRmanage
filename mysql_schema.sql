-- MySQL Database Schema for HR Management System
-- This script creates all necessary tables with proper relationships

-- Create the database if it doesn't exist
CREATE DATABASE IF NOT EXISTS hr_management_dev 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

USE hr_management_dev;

-- Create roles table first (since other tables reference it)
CREATE TABLE role (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    permissions TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create departments table
CREATE TABLE department (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT,
    parent_id INT,
    manager_id INT,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (parent_id) REFERENCES department(id),
    FOREIGN KEY (manager_id) REFERENCES user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create positions table
CREATE TABLE position (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create ranks table
CREATE TABLE rank (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    code VARCHAR(20) UNIQUE NOT NULL,
    description TEXT,
    level INT NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create shifts table
CREATE TABLE shift (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create users table
CREATE TABLE user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(120) NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    employee_code VARCHAR(20) UNIQUE NOT NULL,
    department_id INT,
    position_id INT,
    rank_id INT,
    manager_id INT,
    hire_date DATE,
    phone VARCHAR(20),
    applied_position VARCHAR(100),
    recruitment_status VARCHAR(20) DEFAULT 'pending',
    notes TEXT,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    password_changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    must_change_password BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (department_id) REFERENCES department(id),
    FOREIGN KEY (position_id) REFERENCES position(id),
    FOREIGN KEY (rank_id) REFERENCES rank(id),
    FOREIGN KEY (manager_id) REFERENCES user(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create user_roles association table
CREATE TABLE user_roles (
    user_id INT,
    role_id INT,
    PRIMARY KEY (user_id, role_id),
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES role(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create projects table
CREATE TABLE project (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    project_type VARCHAR(20) DEFAULT 'software',
    project_manager_id INT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (project_manager_id) REFERENCES user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create project_assignments table
CREATE TABLE project_assignment (
    id INT AUTO_INCREMENT PRIMARY KEY,
    project_id INT NOT NULL,
    employee_id INT NOT NULL,
    role VARCHAR(100) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES user(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create attendance table
CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    date DATE NOT NULL,
    check_in DATETIME,
    check_out DATETIME,
    status VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES user(id) ON DELETE CASCADE,
    UNIQUE KEY unique_employee_date (employee_id, date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create leave_requests table
CREATE TABLE leave_request (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    leave_type VARCHAR(50) NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT,
    status VARCHAR(20) DEFAULT 'pending',
    approved_by INT,
    approved_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES user(id) ON DELETE CASCADE,
    FOREIGN KEY (approved_by) REFERENCES user(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Create worklogs table
CREATE TABLE worklog (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_id INT NOT NULL,
    project_id INT NOT NULL,
    date DATE NOT NULL,
    hours FLOAT NOT NULL,
    description TEXT,
    status VARCHAR(20) DEFAULT 'submitted',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES user(id) ON DELETE CASCADE,
    FOREIGN KEY (project_id) REFERENCES project(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert default roles
INSERT INTO role (name, description, permissions) VALUES
('admin', 'Administrator with full system access', '{"admin": true, "hr": true, "employee": true, "project": true, "reports": true, "attendance": true, "recruitment": true}'),
('hr', 'Human Resources with HR-specific permissions', '{"hr": true, "employee": true, "reports": true}'),
('employee', 'Regular employee with limited access', '{"employee": true}'),
('pm', 'Project Manager with project-specific permissions', '{"project": true}');

-- Insert sample departments
INSERT INTO department (name, code, description) VALUES
('Human Resources', 'HR', 'Human Resources Department'),
('Information Technology', 'IT', 'Information Technology Department'),
('Finance', 'FIN', 'Finance Department'),
('Marketing', 'MKT', 'Marketing Department'),
('Sales', 'SALES', 'Sales Department');

-- Insert sample positions
INSERT INTO position (name, description) VALUES
('CEO', 'Chief Executive Officer'),
('CTO', 'Chief Technology Officer'),
('HR Manager', 'Human Resources Manager'),
('Team Lead', 'Team Leader/Supervisor'),
('Senior Developer', 'Senior Software Developer'),
('Developer', 'Software Developer'),
('Junior Developer', 'Junior Software Developer'),
('HR Specialist', 'Human Resources Specialist'),
('Accountant', 'Financial Accountant'),
('Marketing Specialist', 'Marketing Specialist');

-- Insert sample ranks
INSERT INTO rank (name, code, level, description) VALUES
('Intern', 'INT', 1, 'Internship Level'),
('Fresher', 'FRS', 2, 'Entry Level'),
('Junior', 'JUN', 3, 'Junior Level'),
('Middle', 'MID', 4, 'Middle Level'),
('Senior', 'SR', 5, 'Senior Level'),
('Lead', 'LD', 6, 'Lead Level'),
('Manager', 'MG', 7, 'Management Level'),
('Director', 'DIR', 8, 'Director Level'),
('VP', 'VP', 9, 'Vice President'),
('Executive', 'EXEC', 10, 'Executive Level');

-- Create the admin user
-- Note: The password hash below is a placeholder. The actual hash will be created by the init script.
-- The hash for 'Admin@123' should be generated using Werkzeug's generate_password_hash function.
INSERT INTO user (username, email, password_hash, first_name, last_name, employee_code, status, hire_date, phone, must_change_password) VALUES
('admin', 'admin@congty.vn', '$2b$12$example_hash_placeholder', 'Quản trị', 'Hệ thống', 'EMP001', 'active', CURDATE(), '+84-123456789', TRUE);

-- Assign admin role to the admin user (assuming user id 1 and admin role id 1)
INSERT INTO user_roles (user_id, role_id) VALUES (1, 1);

-- Create indexes for better performance
CREATE INDEX idx_attendance_employee_date ON attendance(employee_id, date);
CREATE INDEX idx_leave_request_employee_status ON leave_request(employee_id, status);
CREATE INDEX idx_project_assignment_employee ON project_assignment(employee_id);
CREATE INDEX idx_worklog_employee_date ON worklog(employee_id, date);
CREATE INDEX idx_user_department ON user(department_id);
CREATE INDEX idx_user_position ON user(position_id);
CREATE INDEX idx_user_rank ON user(rank_id);

-- Grant necessary privileges (uncomment and run as MySQL root user if needed)
-- GRANT ALL PRIVILEGES ON hr_management_dev.* TO 'hr_user'@'localhost';
-- FLUSH PRIVILEGES;