# 🛡️ CyberGuardian AI - Cybercrime Reporting Portal

**Team Name:** Pixel (Precision Innovators Xceeding Expectations Limitlessly)

**Team Members:**
- Bandaru Lakshith
- Ponnada Shanmukha Raju
- V. Ram Kishore
- Harsha Jetti

---

## 📋 Project Overview

CyberGuardian AI is an intelligent cybercrime detection and reporting portal that uses Natural Language Processing (NLP) to automatically detect cybercrime types, generate PDF reports, track complaints, and visualize cybercrime hotspots dynamically on a map.

---

## 🎯 Key Features

### 1. **NLP-Based Cybercrime Detection**
- Automatically detects cybercrime types from user complaints
- Supports multiple cybercrime categories:
  - Phishing
  - Hacking
  - Ransomware
  - Identity Theft
  - Cyberbullying
  - Online Fraud
  - Social Media Crime
  - Data Breach

### 2. **PDF Report Generation**
- Instant PDF generation with complaint details
- Includes acknowledgment number for tracking
- Professional report format with CyberGuardian branding

### 3. **Interactive Hotspot Map**
- Real-time visualization of cybercrime hotspots across India
- Dynamic markers showing crime types and incident counts
- Auto-refresh every 10 seconds
- Browser notifications for high-risk areas

### 4. **CyberBot Assistant**
- Interactive chatbot for user guidance
- Answers queries about different cybercrime types
- Provides real-time assistance
- Text-based interface

### 5. **Complaint Tracking**
- Unique acknowledgment number for each complaint
- Real-time complaint status tracking
- Complete complaint history

### 6. **Multi-language Support**
- Detects English keywords in multi-language text
- Supports complaints written in various languages

---

## 📁 Folder Structure

```
CyberGuardian-AI/
│
├── main.py                    # Core logic (NLP, Hotspot, Complaint Manager, Chatbot)
├── app.py                     # Flask routes and API endpoints
├── requirements.txt           # Python dependencies
├── Dockerfile                 # Docker configuration
├── .gitignore                # Git ignore rules
├── README.md                 # This file
│
├── templates/
│   └── index.html            # Main web interface
│
├── run.bat                   # Windows batch file (Docker)
├── stop.bat                 # Stop Docker container
└── run_local.bat            # Run without Docker
```

---

## 🚀 Installation & Setup

### Prerequisites

**Option 1: Using Docker (Recommended)**
- Docker Desktop installed and running
- Windows OS (for batch files)

**Option 2: Running Locally**
- Python 3.12.8
- pip (Python package installer)

---

## 📦 Setup Instructions

### Step 1: Clone or Download Project

Download all project files and place them in a folder named `CyberGuardian-AI`

### Step 2: Install Dependencies (Local Setup)

Open VSCode Terminal (`` Ctrl + ` ``) and run:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# For PowerShell:
venv\Scripts\Activate.ps1

# For Command Prompt:
venv\Scripts\activate.bat

# For Git Bash:
source venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Run the Application

**Method 1: Local (VSCode Terminal)**
```bash
python main.py
```

**Method 2: Using Docker**
```bash
# Double-click run.bat
# OR run in terminal:
run.bat
```

### Step 4: Access the Application

Open your browser and navigate to:
```
http://localhost:7860
```

---

## 🔧 VSCode Terminal Commands

### Quick Start Commands

```bash
# 1. Navigate to project folder
cd CyberGuardian-AI

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment (choose your terminal)
venv\Scripts\Activate.ps1      # PowerShell
venv\Scripts\activate.bat       # CMD
source venv/Scripts/activate    # Git Bash

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run application
python main.py

# 6. Stop application
# Press Ctrl+C

# 7. Deactivate virtual environment
deactivate
```

---

## 🌐 API Endpoints

### 1. Submit Complaint
- **URL:** `POST /submit-complaint`
- **Body:**
  ```json
  {
    "user_name": "John Doe",
    "user_email": "john@example.com",
    "complaint_text": "I lost money by sharing OTP",
    "files_count": 2
  }
  ```
- **Response:**
  ```json
  {
    "success": true,
    "acknowledgment_number": "CG-20260119123456-ABC123",
    "detected_crimes": ["Phishing"],
    "is_new_crime": false,
    "timestamp": "2026-01-19 12:34:56"
  }
  ```

### 2. Detect Cybercrime
- **URL:** `POST /detect-cybercrime`
- **Body:**
  ```json
  {
    "complaint_text": "My account got hacked"
  }
  ```
- **Response:**
  ```json
  {
    "success": true,
    "detected_crimes": ["Hacking"]
  }
  ```

### 3. Get Hotspots
- **URL:** `GET /get-hotspots`
- **Response:**
  ```json
  {
    "success": true,
    "hotspots": [
      {
        "state": "Maharashtra",
        "lat": 19.7515,
        "lng": 75.7139,
        "crime_type": "Phishing",
        "count": 45
      }
    ]
  }
  ```

### 4. Chatbot
- **URL:** `POST /chatbot`
- **Body:**
  ```json
  {
    "message": "What is phishing?"
  }
  ```
- **Response:**
  ```json
  {
    "success": true,
    "response": "Phishing is a type of cybercrime where..."
  }
  ```

### 5. Get All Complaints
- **URL:** `GET /get-complaints`
- **Response:**
  ```json
  {
    "success": true,
    "complaints": [...],
    "total_count": 25
  }
  ```

### 6. Track Complaint
- **URL:** `GET /track-complaint/<acknowledgment_number>`
- **Response:**
  ```json
  {
    "success": true,
    "complaint": {
      "acknowledgment_number": "CG-20260119123456-ABC123",
      "status": "Submitted",
      ...
    }
  }
  ```

---

## 🛠️ Technologies Used

| Technology | Purpose | Version |
|------------|---------|---------|
| Python | Backend Logic | 3.12.8 |
| Flask | Web Framework | 3.0.0 |
| HTML/CSS/JS | Frontend UI | - |
| Leaflet.js | Interactive Maps | 1.9.4 |
| jsPDF | PDF Generation | 2.5.1 |
| NLP (Keyword) | Crime Detection | Custom |

---

## 📊 How It Works

### Workflow

1. **User Registration/Login**
   - Users enter their details (name, email)

2. **Complaint Submission**
   - User describes the cybercrime incident
   - Can upload up to 5 evidence files

3. **NLP Detection**
   - System analyzes complaint text
   - Automatically detects cybercrime type using keyword mapping

4. **PDF Generation**
   - System generates professional PDF report
   - Includes acknowledgment number and detected crimes

5. **Hotspot Visualization**
   - Real-time map shows cybercrime hotspots
   - Updates every 10 seconds

6. **CyberBot Assistance**
   - Users can chat with bot for guidance
   - Get information about different cybercrimes

---

## 🧪 Testing Examples

### Test Case 1: Phishing Detection
**Input:** "I lost money by sharing OTP"  
**Expected Output:** Phishing

### Test Case 2: Hacking Detection
**Input:** "My social media account got hacked"  
**Expected Output:** Hacking

### Test Case 3: Ransomware Detection
**Input:** "Ransomware locked all my files"  
**Expected Output:** Ransomware

### Test Case 4: Multiple Crimes
**Input:** "Someone hacked my account and stole my identity"  
**Expected Output:** Hacking, Identity Theft

---

## 🔍 Troubleshooting

### Issue: "Python is not recognized"
**Solution:**
```bash
# Use 'py' instead
py -m venv venv
py main.py
```

### Issue: Cannot activate virtual environment (PowerShell)
**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
venv\Scripts\Activate.ps1
```

### Issue: Port 7860 already in use
**Solution:**
```bash
# Windows
netstat -ano | findstr :7860
taskkill /PID  /F

# Change port in main.py (line: app.run(port=7860))
```

### Issue: Module not found
**Solution:**
```bash
# Ensure virtual environment is activated
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 📱 Features in Detail

### 1. NLP Detection Algorithm
```python
# Keyword-based detection
Keywords: {
    'Phishing': ['phishing', 'otp', 'password', 'bank', 'card'],
    'Hacking': ['hacked', 'hack', 'unauthorized', 'breach'],
    'Ransomware': ['ransomware', 'encrypted', 'ransom'],
    ...
}
```

### 2. PDF Report Structure
- Header with CyberGuardian branding
- Acknowledgment number
- User information
- Complaint description
- Detected cybercrime types
- New crime indicator
- Timestamp

### 3. Hotspot Map Features
- Interactive markers
- Pop-up with crime details
- Auto-refresh mechanism
- Browser notifications
- 10 major Indian states covered

### 4. Chatbot Capabilities
- Greeting responses
- Cybercrime definitions
- Type-specific information
- General guidance

---

## 🔮 Future Enhancements

1. **NCRP Portal Integration**
   - Direct complaint submission to National Cyber Crime Reporting Portal
   - Real-time status synchronization

2. **Advanced AI/ML Models**
   - Deep learning for better accuracy
   - Multi-language NLP support
   - Sentiment analysis

3. **Enhanced Analytics**
   - Heatmaps for crime density
   - Trend analysis graphs
   - Predictive analytics

4. **Mobile Application**
   - iOS and Android apps
   - Push notifications
   - Offline support

5. **User Dashboard**
   - Complaint history
   - Status tracking
   - Analytics and reports

---

## 📄 License

This project is developed for educational purposes as part of a cybersecurity initiative.

---

## 📞 Contact

For any queries or support:
- **Contact Number:** 8317578088
- **Team:** Pixel

---

## 🙏 Acknowledgments

Special thanks to all team members for their dedication and hard work in developing CyberGuardian AI.

---

**Stay Safe Online! 🛡️**