# CampusConnect

An extraordinary campus management platform for students that revolutionizes campus life through innovative features.

## 🚀 Features

### 🔄 Borrow & Share
- **Smart Item Sharing**: Share textbooks, electronics, and other items with fellow students
- **AI-Powered Matching**: Intelligent algorithm to match borrowers with available items
- **Rating & Review System**: Build trust through comprehensive rating system
- **Real-time Availability**: Live updates on item availability
- **Secure Transactions**: Safe and secure borrowing process

### 🔍 Lost & Found
- **AI-Powered Matching**: Advanced image recognition to match lost and found items
- **Smart Search**: Intelligent search with multiple criteria
- **Location Mapping**: GPS-based location tracking for items
- **Instant Notifications**: Real-time alerts for potential matches
- **Reward System**: Optional reward system for returned items

### 🤝 Volunteer Hub
- **Skill-Based Matching**: Match volunteers with opportunities based on skills
- **Achievement System**: Earn badges and track volunteer hours
- **Event Management**: Comprehensive event organization tools
- **Impact Tracking**: Monitor your contribution to the community
- **Leaderboards**: Gamified volunteer experience

### 📚 Book Marketplace
- **Smart Price Comparison**: Compare prices across different sellers
- **Condition Assessment**: Detailed book condition information
- **Wishlist System**: Save books for later purchase
- **Negotiation Platform**: In-app messaging for price negotiations
- **Course-based Recommendations**: Books tailored to your courses

### 📝 Notes Sharing
- **Subject Categorization**: Organize notes by subjects and topics
- **PDF Viewer & Annotations**: Built-in PDF viewer with annotation tools
- **Rating System**: Community-driven quality ratings
- **Advanced Search**: AI-powered search across all notes
- **Collaborative Features**: Share and collaborate on study materials

## 🛠️ Technology Stack

- **Backend**: Python 3.9+ with Flask framework
- **Database**: MySQL with SQLAlchemy ORM
- **Frontend**: HTML5, CSS3, JavaScript (ES6+), Bootstrap 5
- **Real-time Features**: Socket.IO for live updates
- **File Handling**: Pillow for image processing
- **Security**: Flask-Login, WTForms with CSRF protection
- **Email**: Flask-Mail for notifications
- **Caching**: Redis for session management and caching

## 📋 Installation

### Prerequisites
- Python 3.9 or higher
- MySQL 8.0 or higher
- Redis (optional, for real-time features)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/campusconnect.git
   cd campusconnect
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Configure MySQL Database**
   ```sql
   CREATE DATABASE campusconnect;
   CREATE USER 'campusconnect_user'@'localhost' IDENTIFIED BY 'your_password';
   GRANT ALL PRIVILEGES ON campusconnect.* TO 'campusconnect_user'@'localhost';
   FLUSH PRIVILEGES;
   ```

6. **Initialize the database**
   ```bash
   python init_db.py
   ```

7. **Run the application**
   ```bash
   python run.py
   ```

The application will be available at `http://localhost:5000`

## 🔧 Configuration

### Environment Variables

```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
FLASK_CONFIG=development

# Database Configuration
DATABASE_URL=mysql+pymysql://username:password@localhost/campusconnect

# Mail Configuration
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password

# Redis Configuration (Optional)
REDIS_URL=redis://localhost:6379/0
```

## 📁 Project Structure

```
CampusConnect/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── forms.py
│   │   └── routes.py
│   ├── main/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── borrow_share/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── lost_found/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── volunteer/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── books/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── notes/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py
│   ├── static/
│   │   ├── css/
│   │   ├── js/
│   │   └── uploads/
│   └── templates/
│       ├── base.html
│       ├── main/
│       ├── auth/
│       └── ...
├── config.py
├── requirements.txt
├── init_db.py
├── run.py
└── README.md
```

## 🚀 Deployment

### Production Deployment

1. **Set environment to production**
   ```bash
   export FLASK_CONFIG=production
   ```

2. **Use a production WSGI server**
   ```bash
   gunicorn -w 4 -b 0.0.0.0:8000 run:app
   ```

3. **Set up reverse proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Team

- **Lead Developer**: Your Name
- **UI/UX Designer**: Design Team
- **Backend Specialist**: Backend Team

## 🆘 Support

If you encounter any issues or have questions:

1. Check the [Issues](https://github.com/your-username/campusconnect/issues) page
2. Create a new issue with detailed information
3. Contact support at support@campusconnect.com

## 🔮 Future Enhancements

- [ ] Mobile app development (React Native)
- [ ] AI-powered recommendation engine
- [ ] Integration with university systems
- [ ] Advanced analytics dashboard
- [ ] Multi-campus support
- [ ] Blockchain-based reputation system

## 🙏 Acknowledgments

- Flask community for the amazing framework
- Bootstrap team for the UI components
- All contributors and beta testers

---

**Made with ❤️ for students, by students**