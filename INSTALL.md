# CampusConnect - Installation & Setup Guide

## Prerequisites

Before running CampusConnect, ensure you have the following installed:

1. **Python 3.9+**: Download from [python.org](https://python.org)
2. **MySQL 8.0+**: Download from [mysql.com](https://mysql.com)
3. **Git**: Download from [git-scm.com](https://git-scm.com)

## Quick Start

### Step 1: Clone and Setup

```bash
# Clone the repository
git clone https://github.com/your-username/campusconnect.git
cd campusconnect

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Database Setup

1. **Create MySQL Database:**
```sql
CREATE DATABASE campusconnect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. **Update Database Configuration:**
Edit the `.env` file:
```env
DATABASE_URL=mysql+pymysql://your_username:your_password@localhost/campusconnect
```

### Step 3: Initialize Database

```bash
python init_db.py
```

This will create all necessary tables and add initial data including:
- Admin user (username: admin - please change default password after first login)
- Sample skills for volunteers
- Default categories

### Step 4: Run the Application

```bash
python run.py
```

Visit `http://localhost:5000` to access CampusConnect!

## Default Admin Account

**Admin Account:**
- Username: `admin`
- Password: Default password set during database initialization - please change after first login for security

## Features Overview

🔄 **Borrow & Share**: Share items with fellow students
🔍 **Lost & Found**: AI-powered lost item matching
🤝 **Volunteer Hub**: Community service management
📚 **Book Marketplace**: Buy and sell academic books
📝 **Notes Sharing**: Collaborative study materials

## Need Help?

- Check the main README.md for detailed documentation
- Create an issue on GitHub for bug reports
- Contact: support@campusconnect.com

---

**Happy Connecting! 🎓**