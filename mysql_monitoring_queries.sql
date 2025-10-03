-- =========================================================
-- CAMPUSCONNECT MYSQL WORKBENCH MONITORING SETUP
-- Professional Real-Time Database Monitoring
-- =========================================================

-- ===== 1. BASIC CONNECTION TEST =====
SELECT 
    '🔌 CONNECTION STATUS' as test_type,
    DATABASE() as current_db,
    USER() as current_user,
    VERSION() as mysql_version,
    NOW() as server_time,
    CONNECTION_ID() as connection_id;

-- ===== 2. REAL-TIME USER MONITORING =====
-- Run this query every 10 seconds to monitor registrations
SELECT 
    '👥 RECENT USERS' as section,
    CONCAT('🆕 ', first_name, ' ', last_name) as user_name,
    username,
    email,
    student_id,
    course,
    year_of_study,
    department,
    CASE 
        WHEN is_hosteller = 1 THEN CONCAT('🏠 ', COALESCE(hostel_name, 'Unknown'), ' - Room ', COALESCE(room_number, 'N/A'))
        ELSE '🏠 Day Scholar'
    END as housing_info,
    CASE 
        WHEN is_active = 1 THEN '✅ ACTIVE'
        ELSE '❌ INACTIVE'
    END as status,
    date_joined as registered_at,
    last_seen,
    CASE 
        WHEN last_seen IS NULL THEN 'Never logged in'
        WHEN last_seen >= NOW() - INTERVAL 5 MINUTE THEN '🟢 Online'
        WHEN last_seen >= NOW() - INTERVAL 1 HOUR THEN '🟡 Recently Active'
        ELSE '🔴 Offline'
    END as activity_status
FROM user 
ORDER BY date_joined DESC 
LIMIT 20;

-- ===== 3. REGISTRATION ACTIVITY DASHBOARD =====
SELECT 
    '📊 REGISTRATION STATS' as section,
    COUNT(*) as total_users,
    COUNT(CASE WHEN DATE(date_joined) = CURDATE() THEN 1 END) as registered_today,
    COUNT(CASE WHEN date_joined >= NOW() - INTERVAL 1 HOUR THEN 1 END) as registered_last_hour,
    COUNT(CASE WHEN last_seen >= NOW() - INTERVAL 1 HOUR THEN 1 END) as active_last_hour,
    COUNT(CASE WHEN is_hosteller = 1 THEN 1 END) as hostellers,
    COUNT(CASE WHEN is_hosteller = 0 THEN 1 END) as day_scholars,
    ROUND(AVG(year_of_study), 1) as avg_year_of_study
FROM user;

-- ===== 4. LIVE REGISTRATION MONITOR =====
-- Keep this query running to see new registrations in real-time
SELECT 
    CONCAT('🎉 NEW REGISTRATION: ', first_name, ' ', last_name) as alert,
    CONCAT('📧 ', email) as contact,
    CONCAT('🆔 ', student_id) as id_info,
    CONCAT('📚 ', course, ' - Year ', year_of_study) as academic,
    CONCAT('🏢 ', department) as dept,
    date_joined as when_registered,
    TIMESTAMPDIFF(SECOND, date_joined, NOW()) as seconds_ago
FROM user 
WHERE date_joined >= NOW() - INTERVAL 10 MINUTE
ORDER BY date_joined DESC;

-- ===== 5. LOGIN ACTIVITY MONITOR =====
SELECT 
    CONCAT('🔑 LOGIN: ', first_name, ' ', last_name) as user_info,
    username,
    last_seen as last_login,
    TIMESTAMPDIFF(MINUTE, last_seen, NOW()) as minutes_ago,
    CASE 
        WHEN last_seen >= NOW() - INTERVAL 5 MINUTE THEN '🟢 Just logged in'
        WHEN last_seen >= NOW() - INTERVAL 30 MINUTE THEN '🟡 Recent login'
        ELSE '🔴 Older login'
    END as login_status
FROM user 
WHERE last_seen IS NOT NULL 
ORDER BY last_seen DESC 
LIMIT 15;

-- ===== 6. DATABASE PERFORMANCE MONITOR =====
SELECT 
    '⚡ PERFORMANCE METRICS' as section,
    TABLE_NAME as table_name,
    TABLE_ROWS as row_count,
    ROUND((DATA_LENGTH + INDEX_LENGTH) / 1024 / 1024, 2) as size_mb,
    ROUND(DATA_LENGTH / 1024 / 1024, 2) as data_mb,
    ROUND(INDEX_LENGTH / 1024 / 1024, 2) as index_mb,
    CREATE_TIME as created,
    UPDATE_TIME as last_updated
FROM information_schema.TABLES 
WHERE TABLE_SCHEMA = 'campusconnect'
ORDER BY (DATA_LENGTH + INDEX_LENGTH) DESC;

-- ===== 7. CONNECTION POOL STATUS =====
SHOW STATUS LIKE 'Threads%';
SHOW STATUS LIKE 'Connections';
SHOW STATUS LIKE 'Max_used_connections';

-- ===== 8. QUERY PERFORMANCE ANALYSIS =====
SELECT 
    '🐌 SLOW QUERIES' as section,
    start_time,
    user_host,
    ROUND(query_time, 2) as query_time_sec,
    ROUND(lock_time, 2) as lock_time_sec,
    rows_sent,
    rows_examined,
    LEFT(sql_text, 100) as query_preview
FROM mysql.slow_log 
WHERE start_time >= NOW() - INTERVAL 1 HOUR
ORDER BY query_time DESC
LIMIT 10;

-- ===== 9. DATA INTEGRITY CHECKS =====
-- Check for duplicate usernames
SELECT 
    '⚠️ DUPLICATE CHECK' as check_type,
    'Username Duplicates' as issue,
    username,
    COUNT(*) as count
FROM user 
GROUP BY username 
HAVING COUNT(*) > 1;

-- Check for duplicate emails
SELECT 
    '⚠️ DUPLICATE CHECK' as check_type,
    'Email Duplicates' as issue,
    email,
    COUNT(*) as count
FROM user 
GROUP BY email 
HAVING COUNT(*) > 1;

-- Check for duplicate student IDs
SELECT 
    '⚠️ DUPLICATE CHECK' as check_type,
    'Student ID Duplicates' as issue,
    student_id,
    COUNT(*) as count
FROM user 
GROUP BY student_id 
HAVING COUNT(*) > 1;

-- ===== 10. REGISTRATION TRENDS =====
SELECT 
    '📈 TRENDS' as section,
    DATE(date_joined) as date,
    COUNT(*) as registrations,
    COUNT(CASE WHEN is_hosteller = 1 THEN 1 END) as hostellers,
    COUNT(CASE WHEN is_hosteller = 0 THEN 1 END) as day_scholars,
    GROUP_CONCAT(DISTINCT course ORDER BY course) as courses_registered
FROM user 
WHERE date_joined >= NOW() - INTERVAL 7 DAY
GROUP BY DATE(date_joined)
ORDER BY date DESC;

-- ===== 11. LIVE ACTIVITY FEED =====
-- This creates a real-time activity feed
CREATE OR REPLACE VIEW live_activity_feed AS
SELECT 
    'REGISTRATION' as event_type,
    CONCAT('🆕 New user registered: ', first_name, ' ', last_name, ' (', username, ')') as description,
    date_joined as event_time,
    user.id as user_id,
    '🎉' as icon
FROM user 
WHERE date_joined >= NOW() - INTERVAL 1 HOUR

UNION ALL

SELECT 
    'LOGIN' as event_type,
    CONCAT('🔑 User login: ', first_name, ' ', last_name, ' (', username, ')') as description,
    last_seen as event_time,
    user.id as user_id,
    '🔑' as icon
FROM user 
WHERE last_seen >= NOW() - INTERVAL 1 HOUR 
  AND last_seen IS NOT NULL

ORDER BY event_time DESC;

-- Query the live feed
SELECT * FROM live_activity_feed;

-- ===== 12. EMERGENCY DIAGNOSTICS =====
-- If something goes wrong, run these:

-- Check current processes
SELECT 
    ID,
    USER,
    HOST,
    DB,
    COMMAND,
    TIME,
    STATE,
    LEFT(INFO, 50) as QUERY_PREVIEW
FROM INFORMATION_SCHEMA.PROCESSLIST 
WHERE DB = 'campusconnect' OR COMMAND != 'Sleep'
ORDER BY TIME DESC;

-- Check table locks
SELECT 
    TABLE_SCHEMA,
    TABLE_NAME,
    TABLE_TYPE,
    ENGINE,
    TABLE_ROWS,
    TABLE_COMMENT
FROM INFORMATION_SCHEMA.TABLES 
WHERE TABLE_SCHEMA = 'campusconnect'
ORDER BY TABLE_ROWS DESC;

-- Check for errors
SELECT 
    logged,
    thread_id,
    prio,
    error_code,
    subsystem,
    LEFT(data, 100) as error_preview
FROM performance_schema.error_log 
WHERE logged >= NOW() - INTERVAL 1 HOUR
ORDER BY logged DESC
LIMIT 10;

-- =========================================================
-- HOW TO USE THESE QUERIES:
-- =========================================================
-- 1. Copy and paste each section into separate tabs in MySQL Workbench
-- 2. Set auto-refresh for monitoring queries (every 10-30 seconds)
-- 3. Keep the "REAL-TIME USER MONITORING" query running while testing
-- 4. Use "LIVE REGISTRATION MONITOR" to see new registrations immediately
-- 5. Run "EMERGENCY DIAGNOSTICS" if you encounter issues
-- 
-- TESTING STEPS:
-- 1. Run the registration form at: http://localhost:5000/auth/simple-register
-- 2. Watch the monitoring queries update in real-time
-- 3. Check the live activity feed for new events
-- =========================================================