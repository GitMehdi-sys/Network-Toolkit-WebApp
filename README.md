# 🌐 Network Toolkit
[![License: MIT](https://img.shields.io/badge/License-MIT-red.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-black.svg)](https://www.python.org/downloads/)
[![Flask](https://img.shields.io/badge/Flask-3.0.0-red.svg)](https://flask.palletsprojects.com/)
[![Code Style](https://img.shields.io/badge/code%20style-professional-black.svg)](https://github.com/elmehdi/network-toolkit)


A professional, full-stack web application for network diagnostics and analysis. Built with Flask (Python) and Vanilla JavaScript, this toolkit provides essential network utilities in a clean, modern interface with a sleek black and red theme.

![Network Toolkit](https://via.placeholder.com/800x400/0a0a0a/dc2626?text=Network+Toolkit)

## ✨ Features

### 🔍 IP Information Lookup
- Get detailed information about any IP address
- Display: Country, City, Region, ISP, ASN, Coordinates
- Powered by ip-api.com

### 🌍 DNS Lookup
- Query DNS records for any domain
- View A, AAAA, MX, and NS records
- Clean, organized results display

### 📡 Ping Tool
- Ping any host or IP address
- Display latency, packet loss, and statistics
- Real-time ping output with formatted results

### 🔌 Port Checker
- Check if a specific port is open or closed
- Fast TCP connection testing
- Support for all ports (1-65535)

## 🔒 Security Features

- **Rate Limiting**: 10 requests per 60 seconds per IP address
- **Input Sanitization**: HTML escaping and validation on all inputs
- **Command Injection Prevention**: Secure subprocess execution
- **XSS Protection**: Content sanitization before rendering
- **Timeout Protection**: All network operations have timeouts
- **Comprehensive Validation**: IP, domain, and port validation

## 🛠️ Tech Stack

**Backend:**
- Python 3.8+
- Flask 3.0.0
- Requests library
- Standard library (socket, subprocess, html)

**Frontend:**
- HTML5
- CSS3 (Professional black & red theme)
- Vanilla JavaScript (ES6+)
- Fetch API for async requests

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- `nslookup` command (usually pre-installed on most systems)

## 🚀 Installation

### Local Development

1. **Clone the repository**
```bash
git clone https://github.com/elmehdi/network-toolkit-WebApp.git
cd network-toolkit-WebApp
```

2. **Create a virtual environment** (recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Run the application**
```bash
python app.py
```

5. **Open your browser**
Navigate to: `http://localhost:5000`

---

## 🌐 Deployment

### Deploy to Render

1. **Create a Render account** at [render.com](https://render.com)

2. **Create a new Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure the service:

3. **Configuration Settings:**
```
   Name: network-toolkit
   Environment: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: gunicorn app:app
```

4. **Add to requirements.txt:**
```
   Flask==3.0.0
   requests==2.31.0
   gunicorn==21.2.0
```

5. **Create `render.yaml`** (optional, for infrastructure as code):
```yaml
   services:
     - type: web
       name: network-toolkit
       env: python
       buildCommand: pip install -r requirements.txt
       startCommand: gunicorn app:app
       envVars:
         - key: PYTHON_VERSION
           value: 3.11.0
```

6. **Deploy:**
   - Click "Create Web Service"
   - Render will automatically deploy your app
   - Your app will be live at: `https://network-toolkit.onrender.com`

---

### Deploy to Railway

1. **Create a Railway account** at [railway.app](https://railway.app)

2. **Install Railway CLI** (optional):
```bash
   npm install -g @railway/cli
```

3. **Deploy via GitHub:**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Select your repository
   - Railway auto-detects Python and Flask

4. **Or Deploy via CLI:**
```bash
   railway login
   railway init
   railway up
```

5. **Add to requirements.txt:**
```
   Flask==3.0.0
   requests==2.31.0
   gunicorn==21.2.0
```

6. **Create `Procfile`:**
```
   web: gunicorn app:app
```

7. **Environment Variables** (if needed):
   - Go to your project settings
   - Add variables in the "Variables" tab

8. **Generate Domain:**
   - Railway provides a free domain
   - Go to Settings → Generate Domain
   - Your app will be live at: `https://network-toolkit.up.railway.app`

---

### Deploy to Heroku

1. **Install Heroku CLI**
```bash
   curl https://cli-assets.heroku.com/install.sh | sh
```

2. **Login to Heroku**
```bash
   heroku login
```

3. **Create Heroku app**
```bash
   heroku create network-toolkit
```

4. **Add to requirements.txt:**
```
   Flask==3.0.0
   requests==2.31.0
   gunicorn==21.2.0
```

5. **Create `Procfile`:**
```
   web: gunicorn app:app
```

6. **Deploy:**
```bash
   git add .
   git commit -m "Deploy to Heroku"
   git push heroku main
```

7. **Open the app:**
```bash
   heroku open
```

---

### Production Considerations

When deploying to production:

1. **Set `debug=False`** in `app.py`:
```python
   if __name__ == '__main__':
       app.run(debug=False, host='0.0.0.0', port=5000)
```

2. **Use environment variables** for configuration:
```python
   import os
   app.config['DEBUG'] = os.environ.get('FLASK_DEBUG', 'False') == 'True'
```

3. **Consider using Redis** for rate limiting in production:
```bash
   pip install flask-limiter redis
```

4. **Add logging**:
```python
   import logging
   logging.basicConfig(level=logging.INFO)
```

5. **Use HTTPS** (automatically handled by Render/Railway/Heroku)

---

## 📁 Project Structure
```
network-toolkit/
│
├── app.py                 # Flask backend with rate limiting & security
├── requirements.txt       # Python dependencies
├── Procfile              # For Railway/Heroku deployment
├── render.yaml           # For Render deployment (optional)
├── README.md             # Project documentation
│
├── templates/
│   └── index.html        # Main HTML template
│
└── static/
    ├── css/
    │   └── style.css     # Black & red professional theme
    └── js/
        └── app.js        # Frontend JavaScript logic
```

## 🎨 UI/UX Highlights

- **Professional Black & Red Theme**: Sleek, modern design
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Loading States**: Visual feedback during operations
- **Error Handling**: Clear, user-friendly error messages
- **Card-based Layout**: Clean, organized interface
- **Smooth Animations**: Enhanced user experience
- **Custom Scrollbars**: Theme-matched scrollbars

## 📸 Screenshots

### Main Dashboard
![Dashboard](https://via.placeholder.com/800x500/0a0a0a/dc2626?text=Dashboard+View)

### IP Lookup Results
![IP Lookup](https://via.placeholder.com/800x500/0a0a0a/dc2626?text=IP+Lookup+Results)

### DNS Records
![DNS Lookup](https://via.placeholder.com/800x500/0a0a0a/dc2626?text=DNS+Records)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👨‍💻 Author

**Elmehdi Elmouate**
- GitHub: [@GitMehdi-sys](https://github.com/GitMehdi-sys)

## 🙏 Acknowledgments

- IP geolocation data provided by [ip-api.com](https://ip-api.com)
- Built with Flask and modern web technologies
- Inspired by network diagnostic tools

## 📞 Support

If you have any questions or run into issues, please open an issue on GitHub.

---

⭐ **Star this repository if you found it helpful!** ⭐

**Live Demo:** [https://network-toolkit.onrender.com](https://network-toolkit.onrender.com)
```

---

## **Procfile** (New File for Railway/Heroku)
```

web: gunicorn app:app
