########################################################### settings.py ##################################################################


# -----------------------------
# MYSQL DATABASE CONFIGURATION
# -----------------------------
info = {
    'db': 'Naukri', 
    'username': 'root',
    'password': '*TU#sh2003',
    'host': 'localhost',
    'LB': '127.0.0.1',
    'te_host': 'localhost',
    'SMF': 1
}

# ----------------------------
# EMAIL CONFIGURATION
# ----------------------------
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'tushar.dhama@c-zentrix.com',  # Replace with your email
    'sender_password': 'ttjd eyqz jhsj opig',  # Replace with your app password
    'recipient_email': 'tushardhama3@gmail.com'
}

JOB_MEMORY_FILE = "sent_jobs_memory.json"
JOB_MEMORY_RETENTION_DAYS = 7  # Delete jobs older than 7 days
MAX_JOBS_TO_SEND = 30  # Send max 30 new jobs per run



# ----------------------------
# USER PROFILE & CONFIGURATION
# ----------------------------
USER_PROFILE = """
- 1.8 years of professional experience.
- Skills: Python, SQL, Kafka, Flask, Data Engineering, AWS.
- Looking for: Python Developer, Backend Developer, Data Engineer.
- Experience: Junior to Mid-level.
"""

# ----------------------------
# **NEW** RESUME CONFIGURATION
# ----------------------------
# !!! IMPORTANT: Update this path to the full, local path of your resume file.
# The script will upload this file to Naukri.
# Example Windows: "C:\\Users\\YourName\\Documents\\My_Resume.pdf"
# Example Linux/Mac: "/home/YourName/Documents/My_Resume.pdf"
# Example (if in same folder): "my_resume.pdf"
RESUME_FILE_PATH = "D:\naukri_agent\TUSHAR_DHAMA_RESUME.pdf" # <-- CHANGE THIS


# ----------------------------
# JOB FILTERS
# ----------------------------
JOB_FILTERS = {
    # i) Positions: Keywords used for the main search bar query.
    'positions': [ 
        "Python Developer",
        "Data Engineer", 
        "Data Scientist", 
        "ML Engineer",
        "AI Engineer"
    ],

    # ii) Experience: Minimum experience in years (e.g., 1 matches '1-3 years').
    'min_experience_years': 1, 

    # iii) Freshness: Days since the job was posted. 7 is for last 7 days.
    'freshness_days': 7, 

    # iv) Location: The first location in the list is used for the filter's search box.
    'locations': ["Gurugram", "Noida", "Delhi", "Bangalore"], 

    # v) Salary (CTC): Minimum salary in Lakhs Per Annum (LPA). 
    'min_salary_lacs': 6
}

# -----------------------------
# AGENT RUNTIME CONFIGURATION
# -----------------------------
HEADLESS_MODE = False
QA_MEMORY_FILE = "qa_memory.json"
JOB_MEMORY_FILE = "job_memory.json" # Note: This was different from JOB_MEMORY_FILE above, I'll use this one.