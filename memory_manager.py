import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from thefuzz import fuzz # For fuzzy matching Q&A memory

import settings
from logs import logw
from stamp import Stamp

# -----------------------------
# LOAD ENVIRONMENT & CONFIG
# -----------------------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

try:
    genai.configure(api_key=GEMINI_API_KEY)
    # Using the same model as configured in the previous version
    GEMINI_MODEL = genai.GenerativeModel('gemini-2.5-flash') 
except Exception as e:
    logw("error", f"{Stamp()} - Failed to configure Gemini API: {e}. AI functions will fail.")

# User profile is defined in settings, but we centralize its usage here for AI context
USER_PROFILE = settings.USER_PROFILE
QA_MEMORY_FILE = settings.QA_MEMORY_FILE
# -----------------------------

def load_qa_memory():
    """Loads the question-answer memory from the JSON file."""
    unique_id = Stamp()
    try:
        if not os.path.exists(QA_MEMORY_FILE):
            return {}
        with open(QA_MEMORY_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        logw("error", f"{unique_id} - Could not load Q&A memory file: {e}")
        return {}

def save_qa_memory(memory):
    """Saves the updated question-answer memory to the JSON file."""
    unique_id = Stamp()
    try:
        with open(QA_MEMORY_FILE, 'w') as f:
            json.dump(memory, f, indent=4)
    except Exception as e:
        logw("error", f"{unique_id} - Could not save Q&A memory file: {e}")

# Load memory upon module import
QA_MEMORY = load_qa_memory()

def is_job_relevant(job_details):
    """Uses Gemini AI to determine if a job is relevant based on the user profile."""
    unique_id = Stamp()
    prompt = f"""
    Based on this user profile:
    ---
    {USER_PROFILE}
    ---
    Is the following job relevant? Analyze the title, company, and description.
    Job Details:
    {job_details}
    ---
    Answer with only "YES" or "NO". Do not include any other text or punctuation.
    """
    try:
        response = GEMINI_MODEL.generate_content(prompt)
        decision = response.text.strip().upper()
        return decision == "YES"
    except Exception as e:
        logw("error", f"{unique_id} - Error calling Gemini API for relevance check: {e}")
        return False

def get_answer_for_question(question):
    """Finds or generates an answer for an application question, using Q&A memory."""
    global QA_MEMORY
    unique_id = Stamp()

    try:
        # 1. Check memory for similar questions
        for stored_q, stored_a in QA_MEMORY.items():
            if fuzz.ratio(question.lower(), stored_q.lower()) > 70:
                logw("info", f"{unique_id} - Found similar question in memory: '{stored_q}'")
                return stored_a

        # 2. If not found, generate a new answer using AI
        logw("info", f"{unique_id} - No similar question in memory. Asking AI...")
        prompt = f"""
        Based on this user profile:
        ---
        {USER_PROFILE}
        ---
        Please provide a concise and professional answer to the following application question:
        Question: "{question}"
        Answer directly.
        """
        response = GEMINI_MODEL.generate_content(prompt)
        answer = response.text.strip()

        # 3. Save new answer to memory
        QA_MEMORY[question] = answer
        save_qa_memory(QA_MEMORY)
        logw("info", f"{unique_id} - AI generated new answer and saved to memory: '{answer}'")
        return answer
    except Exception as e:
        logw("error", f"{unique_id} - Error in get_answer_for_question: {e}")
        return "Not available"
