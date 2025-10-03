# 🏆 Enterprise MySQL Workbench Monitoring Guide for CampusConnect

## 📊 **Professional Database Monitoring Setup**

### **1. Connection Setup for Monitoring**

#### **A. Create Monitoring Connection**
```sql
-- In MySQL Workbench, create a new connection:
Connection Name: CampusConnect-Monitor
Hostname: localhost
Port: 3306
Username: root
Password: [your-password]
Default Schema: campusconnect
```

#### **B. Enable Query Logging**
```sql
-- Enable general query log for monitoring
SET GLOBAL general_log = 'ON';
SET GLOBAL general_log_file = 'C:/ProgramData/MySQL/MySQL Server 8.0/Data/campus_queries.log';

-- Enable slow query log for performance monitoring
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 0.5; -- Log queries taking >500ms
SET GLOBAL slow_query_log_file = 'C:/ProgramData/MySQL/MySQL Server 8.0/Data/campus_slow.log';
```

---

### **2. Real-Time User Activity Monitoring**

#### **A. Monitor Active Sessions**
```sql
-- View current connections and active queries
SELECT 
    ID,
    USER,
    HOST,
    DB,
    COMMAND,
    TIME,
    STATE,
    INFO
FROM INFORMATION_SCHEMA.PROCESSLIST 
WHERE DB = 'campusconnect' 
ORDER BY TIME DESC;
```

#### **B. Track User Registrations & Logins**
```sql
-- Monitor new user registrations (real-time)
SELECT 
    id,
    username,
    email,
    first_name,
    last_name,
    student_id,
    course,
    department,
    is_hosteller,
    hostel_name,
    room_number,
    date_joined,
    last_seen,
    is_active
FROM user 
ORDER BY date_joined DESC 
LIMIT 20;

-- Track login activity
SELECT 
    username,
    email,
    first_name,
    last_name,
    last_seen,
    is_active,
    TIMESTAMPDIFF(MINUTE, last_seen, NOW()) as minutes_since_last_seen
FROM user 
WHERE last_seen IS NOT NULL
ORDER BY last_seen DESC;
```

#### **C. Real-Time Registration Monitoring Query**
```sql
-- Run this every 10 seconds to see new registrations
SELECT 
    CONCAT('🆕 NEW USER: ', first_name, ' ', last_name) as alert,
    username,
    email,
    student_id,
    course,
    CASE WHEN is_hosteller = 1 THEN CONCAT('🏠 ', hostel_name, ' - Room ', room_number) ELSE '🏠 Day Scholar' END as housing,
    date_joined,
    'ACTIVE' as status
FROM user 
WHERE date_joined >= NOW() - INTERVAL 1 HOUR
ORDER BY date_joined DESC;
```

---

### **3. Performance Monitoring Dashboard**

#### **A. Connection Pool Status**
Access this via Flask route: `http://localhost:5000/auth/db-health`

#### **B. Database Performance Metrics**
```sql
-- Monitor table sizes and row counts
SELECT 
    TABLE_NAME as 'Table',
    TABLE_ROWS as 'Rows',
    ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) as 'Size (MB)',
    ROUND(DATA_LENGTH / 1024 / 1024, 2) as 'Data (MB)',
    ROUND(INDEX_LENGTH / 1024 / 1024, 2) as 'Index (MB)'
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'campusconnect'
ORDER BY (DATA_LENGTH + INDEX_LENGTH) DESC;

-- Monitor slow queries
SELECT 
    start_time,
    user_host,
    query_time,
    lock_time,
    rows_sent,
    rows_examined,
    sql_text
FROM mysql.slow_log 
WHERE start_time >= NOW() - INTERVAL 1 HOUR
ORDER BY start_time DESC;
```

#### **C. Index Performance Analysis**
```sql
-- Analyze index usage
SELECT 
    OBJECT_SCHEMA,
    OBJECT_NAME,
    INDEX_NAME,
    COUNT_FETCH,
    COUNT_INSERT,
    COUNT_UPDATE,
    COUNT_DELETE
FROM performance_schema.table_io_waits_summary_by_index_usage 
WHERE OBJECT_SCHEMA = 'campusconnect'
ORDER BY COUNT_FETCH DESC;
```

---

### **4. Live Transaction Monitoring**

#### **A. Monitor Authentication Transactions**
```sql
-- Create a view for authentication monitoring
CREATE OR REPLACE VIEW authentication_monitor AS
SELECT 
    'LOGIN_ATTEMPT' as event_type,
    CONCAT(first_name, ' ', last_name) as full_name,
    username,
    email,
    last_seen as event_time,
    CASE WHEN is_active = 1 THEN '✅ SUCCESS' ELSE '❌ BLOCKED' END as status
FROM user 
WHERE last_seen >= NOW() - INTERVAL 15 MINUTE
UNION ALL
SELECT 
    'REGISTRATION' as event_type,
    CONCAT(first_name, ' ', last_name) as full_name,
    username,
    email,
    date_joined as event_time,
    '🆕 NEW USER' as status
FROM user 
WHERE date_joined >= NOW() - INTERVAL 15 MINUTE
ORDER BY event_time DESC;

-- Query the view
SELECT * FROM authentication_monitor;
```

#### **B. Real-Time Error Detection**
```sql
-- Monitor for failed transactions (look for common issues)
SELECT 
    COUNT(*) as duplicate_usernames
FROM user 
GROUP BY username 
HAVING COUNT(*) > 1;

SELECT 
    COUNT(*) as duplicate_emails
FROM user 
GROUP BY email 
HAVING COUNT(*) > 1;

SELECT 
    COUNT(*) as duplicate_student_ids
FROM user 
GROUP BY student_id 
HAVING COUNT(*) > 1;
```

---

### **5. Advanced Monitoring Setup**

#### **A. Create Performance Schema Monitoring**
```sql
-- Enable performance schema for detailed monitoring
UPDATE performance_schema.setup_instruments 
SET ENABLED = 'YES', TIMED = 'YES' 
WHERE NAME LIKE '%statement%';

UPDATE performance_schema.setup_consumers 
SET ENABLED = 'YES' 
WHERE NAME LIKE '%events_statements%';
```

#### **B. Custom Monitoring Table**
```sql
-- Create monitoring log table
CREATE TABLE IF NOT EXISTS monitoring_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    event_type VARCHAR(50),
    event_data JSON,
    user_id INT,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_event_type (event_type),
    INDEX idx_created_at (created_at),
    INDEX idx_user_id (user_id)
);
```

---

### **6. Workbench Dashboard Setup**

#### **A. Create Custom Dashboard**
1. **Open MySQL Workbench**
2. **Go to**: Server → Dashboard
3. **Create Custom Queries**:

```sql
-- Active Users Dashboard
SELECT 
    '👥 ACTIVE USERS' as metric,
    COUNT(*) as count
FROM user 
WHERE last_seen >= NOW() - INTERVAL 30 MINUTE
UNION ALL
SELECT 
    '🆕 NEW REGISTRATIONS (Today)' as metric,
    COUNT(*) as count
FROM user 
WHERE DATE(date_joined) = CURDATE()
UNION ALL
SELECT 
    '🏠 HOSTELLERS' as metric,
    COUNT(*) as count
FROM user 
WHERE is_hosteller = 1;
```

#### **B. Set Up Auto-Refresh Queries**
1. Create a new SQL tab for each monitoring query
2. Set refresh interval to 10-30 seconds
3. Pin tabs for persistent monitoring

---

### **7. Troubleshooting & Debugging**

#### **A. Debug Registration Issues**
```sql
-- If registration fails, check these:

-- 1. Check for constraint violations
SHOW CREATE TABLE user;

-- 2. Check recent error logs
SELECT 
    logged,
    thread_id,
    prio,
    error_code,
    subsystem,
    data
FROM performance_schema.error_log 
WHERE logged >= NOW() - INTERVAL 1 HOUR
ORDER BY logged DESC;

-- 3. Verify form data constraints
SELECT 
    COLUMN_NAME,
    COLUMN_TYPE,
    IS_NULLABLE,
    COLUMN_KEY,
    COLUMN_DEFAULT,
    EXTRA
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'campusconnect' 
AND TABLE_NAME = 'user';
```

#### **B. Monitor Connection Pool Health**
```sql
-- Check connection usage
SHOW STATUS LIKE 'Threads%';
SHOW STATUS LIKE 'Connections';
SHOW STATUS LIKE 'Max_used_connections';

-- Check for deadlocks
SHOW ENGINE INNODB STATUS;
```

---

### **8. Quick Monitoring Commands**

```sql
-- ESSENTIAL MONITORING QUERIES (bookmark these)

-- 1. Recent Activity Summary
SELECT 
    'Last Hour Activity' as period,
    COUNT(CASE WHEN date_joined >= NOW() - INTERVAL 1 HOUR THEN 1 END) as new_users,
    COUNT(CASE WHEN last_seen >= NOW() - INTERVAL 1 HOUR THEN 1 END) as active_users,
    COUNT(*) as total_users
FROM user;

-- 2. System Health Check
SELECT 
    CASE 
        WHEN COUNT(*) > 0 THEN '✅ Database Online'
        ELSE '❌ Database Issue'
    END as health_status,
    COUNT(*) as total_records,
    NOW() as check_time
FROM user;

-- 3. Recent Registrations Detail
SELECT 
    CONCAT('User: ', username, ' (', first_name, ' ', last_name, ')') as user_info,
    CONCAT('📧 ', email, ' | 🆔 ', student_id) as contact_info,
    CONCAT('📚 ', course, ' - Year ', year_of_study, ' (', department, ')') as academic_info,
    CASE WHEN is_hosteller = 1 THEN CONCAT('🏠 ', hostel_name, ' - Room ', room_number) ELSE '🏠 Day Scholar' END as housing_info,
    date_joined as registered_at
FROM user 
WHERE date_joined >= NOW() - INTERVAL 2 HOUR
ORDER BY date_joined DESC;
```

---

## 🎯 **How to Use This Guide**

### **For Development:**
1. **Keep MySQL Workbench open** with the monitoring dashboard
2. **Run the application**: `http://localhost:5000`
3. **Test registration**: Fill the form and submit
4. **Watch in real-time**: See new users appear in Workbench

### **For Testing:**
1. **Open multiple browser tabs**
2. **Register different users** simultaneously
3. **Monitor connection pool** usage
4. **Check for data integrity** issues

### **For Production Deployment:**
1. **Enable query logging** permanently
2. **Set up automated alerts** for slow queries
3. **Monitor connection pool** limits
4. **Regular performance analysis**

---

## 🚀 **Quick Test Instructions**

1. **Start the app**: Already running at `http://localhost:5000`
2. **Open MySQL Workbench**: Connect to campusconnect database
3. **Run this monitoring query**:
   ```sql
   SELECT * FROM user ORDER BY date_joined DESC LIMIT 10;
   ```
4. **Go to registration**: `http://localhost:5000/auth/register`
5. **Fill out the form** with test data
6. **Submit and watch**: New user appears in Workbench immediately!

This enterprise-grade setup gives you professional database monitoring capabilities that any senior developer would be proud of! 🏆