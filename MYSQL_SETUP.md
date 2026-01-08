# MySQL Setup Guide for HR Management System

## 1. Install MySQL Server

### On Windows:
- Download MySQL Community Server from the official website
- Follow the installation wizard
- Set a root password during installation

### On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

### On CentOS/RHEL:
```bash
sudo yum install mysql-server
sudo systemctl start mysqld
sudo mysql_secure_installation
```

## 2. Create Database and User

Connect to MySQL as root:
```bash
mysql -u root -p
```

Execute these commands:
```sql
-- Create databases
CREATE DATABASE hr_management_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE hr_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Create users
CREATE USER 'hr_dev_user'@'localhost' IDENTIFIED BY 'password';
CREATE USER 'hr_user'@'localhost' IDENTIFIED BY 'hr_password';

-- Grant privileges
GRANT ALL PRIVILEGES ON hr_management_dev.* TO 'hr_dev_user'@'localhost';
GRANT ALL PRIVILEGES ON hr_management.* TO 'hr_user'@'localhost';

-- Apply changes
FLUSH PRIVILEGES;
EXIT;
```

## 3. Install Python MySQL Driver

Install the required Python package:
```bash
pip install PyMySQL
```

## 4. Environment Configuration

Create a `.env` file in the project root:
```
DEV_DATABASE_URL=mysql+pymysql://hr_dev_user:password@localhost/hr_management_dev
DATABASE_URL=mysql+pymysql://hr_user:hr_password@localhost/hr_management
SECRET_KEY=your-very-secret-key-here
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

## 5. Initialize the Database

Run the initialization script:
```bash
python init_mysql.py
```

## 6. Alternative: Using the SQL Schema

If you prefer to run the SQL directly:
```bash
mysql -u root -p < mysql_schema.sql
```

## 7. Verify Setup

Test the connection:
```bash
python -c "from app import create_app; app = create_app(); print('MySQL connection successful')"
```

## 8. Run the Application

Start the application with MySQL:
```bash
python run.py
```

## 9. Troubleshooting

### Common Issues:

1. **Connection Error**: 
   - Verify MySQL server is running
   - Check credentials in config.py or .env file
   - Ensure the database exists

2. **Authentication Error**:
   - Check if the MySQL user exists and has proper privileges
   - Verify the password is correct

3. **Character Set Issues**:
   - Ensure utf8mb4 is used for proper Unicode support
   - The schema uses utf8mb4_unicode_ci for proper Vietnamese character support

### Environment Variables:

If you prefer not to modify config.py, you can set environment variables:
```bash
# For development
export DEV_DATABASE_URL="mysql+pymysql://hr_dev_user:password@localhost/hr_management_dev"

# For production
export DATABASE_URL="mysql+pymysql://hr_user:hr_password@localhost/hr_management"
```

## 10. Production Deployment

For production, ensure:
- Strong passwords for database users
- Proper firewall configuration
- SSL/TLS for database connections
- Regular backups
- Proper access controls