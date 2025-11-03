# 📧 Naukri Job Agent

> 🚀 An AI-powered automation tool that scrapes **relevant job listings from Naukri.com** based on your profile and emails them directly to you — with **clickable links** that open in the Naukri mobile app.

---

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![FastAPI](https://img.shields.io/badge/Automation-Bot-orange)
![GeminiAI](https://img.shields.io/badge/AI-GeminiAI-yellow)
![License](https://img.shields.io/badge/License-Educational-lightgrey)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

---

## 🗂️ Table of Contents
- [✨ Features](#-features)
- [📋 Prerequisites](#-prerequisites)
- [🛠️ Installation](#️-installation)
- [⚙️ Configuration](#️-configuration)
- [🔧 Setup Instructions](#-setup-instructions)
- [🎯 Usage](#-usage)
- [📁 Project Structure](#-project-structure)
- [🔄 Workflow](#-workflow)
- [📧 Email Format](#-email-format)
- [⚠️ Important Notes](#️-important-notes)
- [🐛 Troubleshooting](#-troubleshooting)
- [📄 License](#-license)
- [🤝 Contributing](#-contributing)
- [📞 Support](#-support)

---

## ✨ Features

- 🤖 **AI-Powered Relevance Filtering:** Uses **Gemini AI** to analyze and match jobs to your profile.  
- 📬 **Automated Email Notifications:** Curated job listings delivered to your inbox.  
- 📱 **Mobile-Friendly Links:** Click and open jobs directly in the **Naukri mobile app**.  
- 🧠 **Smart Job Filtering:** Filters jobs by experience, location, salary, and freshness.  
- 🗃️ **No Database Needed:** Lightweight, email-based workflow — no DB setup required.  

---

## 📋 Prerequisites

| Requirement | Description                    |
|-------------|--------------------------------|
| 🐍 Python   | Version 3.8 or higher          |
| 💼 Account  | Naukri.com registered account  |
| ✉️ Gmail    | For sending job notifications  |
| 🔑 Gemini   |                                |
|     API Key |  For AI relevance filtering    |

---

## 🛠️ Installation

### 
1. Clone the Repository
git clone <your-repo-url>
cd naukri_agent

2. Create a Virtual Environment
python -m venv myvenv
source myvenv/bin/activate   # On Windows: myvenv\Scripts\activate

3. Install Dependencies
pip install -r requirements.txt

4. Environment Setup
Create a .env file in your project root:
NAUKRI_USERNAME=your_naukri_email
NAUKRI_PASSWORD=your_naukri_password
GEMINI_API_KEY=your_gemini_api_key

⚙️ Configuration
Edit settings.py to suit your preferences.

📧 Email Configuration
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'your_email@gmail.com',
    'sender_password': 'your_app_password',  # Gmail App Password
    'recipient_email': 'your_another_email@gmail.com'
}

💼 Job Filters
JOB_FILTERS = {
    'positions': ["Data Engineer", "Data Scientist", "ML Engineer"],
    'min_experience_years': 1,
    'freshness_days': 7,
    'locations': ["Gurugram", "Noida", "Delhi", "Bangalore"],
    'min_salary_lacs': 4
}

👤 User Profile

USER_PROFILE = """
- 1.6 years of professional experience.
- Skills: Python, SQL, Kafka, Flask, Data Engineering, AWS.
- Looking for: Python Developer, Backend Developer, Data Engineer.
- Experience: Junior to Mid-level.
"""
🔧 Setup Instructions

1. Gmail App Password

Enable 2-Factor Authentication on your Gmail account.

Navigate to Google Account → Security → App Passwords.

Generate a new app password for “Mail”.

Use this 16-character password in EMAIL_CONFIG.

2. Gemini API Key

Visit Google AI Studio.

Create an API key for Gemini.

Add it to your .env file.

3. Naukri Credentials
Use your registered Naukri.com email and password.

🎯 Usage
Run the Full Agent
python main.py
Test Email Functionality

# In main.py, uncomment:
# test_email_functionality()
Test Scraping Only

# In main.py, uncomment:
# test_scraping_only()

📁 Project Structure

naukri_agent/
├── main.py                 # Main orchestrator
├── naukri_scraper.py       # Job scraping logic
├── email_sender.py         # Email sending functionality
├── memory_manager.py       # AI relevance filtering
├── settings.py             # Configuration settings
├── logs.py                 # Logging utilities
├── stamp.py                # Timestamp generation
├── .env                    # Environment variables
└── qa_memory.json          # AI memory cache (auto-generated)

🔄 Workflow
Login: Authenticates with Naukri.com

Scrape: Gathers job listings using filters

Filter: Uses Gemini AI to assess relevance

Email: Sends shortlisted jobs to your inbox

Review: Open jobs directly in the Naukri app

📧 Email Format
Each email includes:

🏢 Job title & company name

📝 Short description

🔗 Direct link (opens in Naukri mobile app)

💼 Clean, mobile-responsive design

⚠️ Important Notes

⏳ Rate Limiting: Built-in delays to prevent being blocked by Naukri.

🕶️ Headless Mode: Set HEADLESS_MODE = True in settings.py to run silently.

⚖️ Legal Use: Follow Naukri.com’s terms of service.

🔢 API Limits: Monitor Gemini API usage to avoid throttling.

🐛 Troubleshooting
Issue	                          Possible Fix
🔐 Login Failures	             Verify Naukri credentials in .env; ensure no CAPTCHA required
📧 Email Not Sending	         Check Gmail App Password, SMTP settings, and 2FA status
❌ No Jobs Found	                Relax filters in settings.py and ensure active internet connection
📝 Description Missing	         Script auto-switches selectors and detailed view fallback

📜 Logs:

Check console output for activity and errors

Screenshots automatically saved during failures

📄 License
This project is for educational and personal use only.
Use responsibly and in compliance with Naukri.com’s Terms of Service.

🤝 Contributing
Contributions, issues, and feature requests are welcome!
Feel free to open a Pull Request or start a Discussion.

📞 Support
If you face issues:

Review the Troubleshooting section

Check the logs for error details

Verify your configuration and credentials

🎉 Happy Job Hunting!
“Automate smartly. Apply confidently.”