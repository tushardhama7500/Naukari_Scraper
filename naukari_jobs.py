##################################################  naukari_jobs.py ###########################################################
import os
import time
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

import settings 
from logs import logw
from stamp import Stamp

# Import the scraper module
import naukri_scraper
from email_sender import send_job_email
from job_memory_manager import load_sent_jobs, save_sent_jobs, mark_jobs_as_sent, get_new_jobs_to_send

# -----------------------------
# LOAD ENVIRONMENT & CONFIG
# -----------------------------
load_dotenv()
NAUKRI_USERNAME = os.getenv("NAUKRI_USERNAME")
NAUKRI_PASSWORD = os.getenv("NAUKRI_PASSWORD")

def main():
    """Main function to orchestrate the job search and email notification."""
    browser = None
    page = None 
    unique_id = Stamp()
    logw("info", f"{unique_id} - Starting Naukri Agent Orchestrator...")

    if not all([NAUKRI_USERNAME, NAUKRI_PASSWORD]):
        logw("error", f"{unique_id} - Missing NAUKRI_USERNAME or NAUKRI_PASSWORD. Check your .env file.")
        return

    try:
        # 1. Load job memory
        logw("info", f"{unique_id} - Loading job memory...")
        job_memory = load_sent_jobs()
        logw("info", f"{unique_id} - Loaded {len(job_memory)} jobs from memory")

        # 2. Setup Playwright Browser
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=settings.HEADLESS_MODE, 
                slow_mo=100,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )

            context = browser.new_context(
                permissions=['geolocation'],
                geolocation={"latitude": 19.0760, "longitude": 72.8777}, 
                viewport={"width": 1280, "height": 800}
            )
            page = context.new_page()
            page.set_default_timeout(45000)

            # 3. Execute Login
            logw("info", f"{unique_id} - Attempting to login to Naukri...")
            if not naukri_scraper.login(page, NAUKRI_USERNAME, NAUKRI_PASSWORD):
                logw("error", f"{unique_id} - Login failed. Exiting.")
                return

            # 4. **NEW** Update Resume
            logw("info", f"{unique_id} - Attempting to update resume...")
            if settings.RESUME_FILE_PATH:
                if not naukri_scraper.update_resume(page, settings.RESUME_FILE_PATH):
                    logw("warning", f"{unique_id} - Resume update failed or was skipped. Check 'RESUME_FILE_PATH' in settings.py.")
                else:
                    logw("info", f"{unique_id} - Resume updated successfully.")
            else:
                logw("info", f"{unique_id} - RESUME_FILE_PATH not set in settings.py. Skipping resume update.")

            # 5. Scrape Jobs for Keywords and collect all relevant jobs
            logw("info", f"{unique_id} - Starting job scraping process...")
            all_relevant_jobs = []
            
            for keyword in settings.JOB_FILTERS['positions']:
                logw("info", f"\n{unique_id} - --- Processing Keyword: '{keyword}' ---")
                
                relevant_jobs = naukri_scraper.scrape_jobs_for_keyword(page, keyword)
                all_relevant_jobs.extend(relevant_jobs)
                
                logw("info", f"{unique_id} - Found {len(relevant_jobs)} relevant jobs for keyword: '{keyword}'.")
                
                # Small delay between keyword searches to avoid rate limiting
                logw("info", f"{unique_id} - Waiting 3 seconds before next keyword...")
                time.sleep(3)

            # 6. Filter out already sent jobs and limit to MAX_JOBS_TO_SEND
            logw("info", f"{unique_id} - Filtering new jobs from memory...")
            jobs_to_send = get_new_jobs_to_send(all_relevant_jobs, job_memory)

            # 7. Send only new jobs via email
            if jobs_to_send:
                logw("info", f"{unique_id} - New jobs to send: {len(jobs_to_send)}")
                logw("info", f"{unique_id} - Sending new jobs via email...")
                email_sent = send_job_email(jobs_to_send)
                if email_sent:
                    logw("info", f"{unique_id} - Successfully sent email with {len(jobs_to_send)} new jobs to {settings.EMAIL_CONFIG['recipient_email']}")
                    
                    # 8. Update job memory with sent jobs
                    job_memory = mark_jobs_as_sent(jobs_to_send, job_memory)
                    save_sent_jobs(job_memory)
                    logw("info", f"{unique_id} - Updated job memory with {len(jobs_to_send)} new jobs")
                else:
                    logw("error", f"{unique_id} - Failed to send email.")
            else:
                logw("info", f"{unique_id} - No new jobs found to send via email.")
            
    except PlaywrightTimeoutError as e:
        logw("error", f"\n{unique_id} - Playwright timeout error: {e}")
        if page:
            try:
                page.screenshot(path="timeout_error_screenshot.png")
                logw("info", f"{unique_id} - Screenshot saved: timeout_error_screenshot.png")
            except Exception as se:
                logw("error", f"{unique_id} - Failed to save screenshot during timeout error. Secondary Error: {se}")
                
    except Exception as e:
        logw("error", f"\n{unique_id} - A critical error occurred in the main process: {e}")
        if page:
            try:
                page.screenshot(path="critical_error_screenshot_final.png")
                logw("info", f"{unique_id} - Screenshot saved: critical_error_screenshot_final.png")
            except Exception as se:
                logw("error", f"{unique_id} - Failed to save final screenshot during critical error cleanup. Secondary Error: {se}")

    finally:
        # Cleanup resources
        if browser:
            try:
                browser.close()
                logw("info", f"{Stamp()} - Browser closed.")
            except Exception as e:
                 logw("error", f"{Stamp()} - Failed to close browser during cleanup: {e}")

        logw("info", f"{Stamp()} - Agent finished.")

def test_email_functionality():
    """Test function to verify email sending works without running the full scraper."""
    unique_id = Stamp()
    logw("info", f"{unique_id} - Testing email functionality...")
    
    # Create test jobs with realistic descriptions
    test_jobs = [
        {
            'title': 'Senior Data Engineer',
            'company': 'Tech Solutions Inc',
            'description': 'Looking for a skilled data engineer with Python, SQL, and AWS experience. Must have 3+ years of experience in data pipeline development, ETL processes, and cloud technologies. Responsibilities include designing and implementing scalable data solutions.',
            'link': 'https://www.naukri.com/job1'
        },
        {
            'title': 'Python Developer',
            'company': 'Innovate Labs',
            'description': 'Join our team as a Python Developer working on cutting-edge web applications. Experience with Flask/Django required. You will be responsible for backend development, API integration, and database management in a fast-paced startup environment.',
            'link': 'https://www.naukri.com/job2'
        },
        {
            'title': 'Data Scientist',
            'company': 'Analytics Pro',
            'description': 'Seeking a Data Scientist with strong statistical background and machine learning expertise. Must be proficient in Python, R, and data visualization tools. Experience with predictive modeling and big data technologies preferred.',
            'link': 'https://www.naukri.com/job3'
        }
    ]
    
    # Test email sending
    success = send_job_email(test_jobs)
    if success:
        logw("info", f"{unique_id} - Email test successful! Check your inbox.")
    else:
        logw("error", f"{unique_id} - Email test failed!")
    
    return success

def test_memory_functionality():
    """Test function to verify job memory system works."""
    unique_id = Stamp()
    logw("info", f"{unique_id} - Testing job memory functionality...")
    
    from job_memory_manager import load_sent_jobs, save_sent_jobs, mark_jobs_as_sent, filter_new_jobs
    
    # Test data
    test_jobs = [
        {
            'title': 'Test Job 1',
            'company': 'Test Company 1',
            'description': 'Test description 1',
            'link': 'https://www.naukri.com/test1'
        },
        {
            'title': 'Test Job 2',
            'company': 'Test Company 2',
            'description': 'Test description 2',
            'link': 'https://www.naukri.com/test2'
        }
    ]
    
    # Load memory
    memory = load_sent_jobs()
    logw("info", f"{unique_id} - Initial memory size: {len(memory)}")
    
    # Mark jobs as sent
    memory = mark_jobs_as_sent(test_jobs, memory)
    save_sent_jobs(memory)
    
    # Load again to verify
    memory = load_sent_jobs()
    logw("info", f"{unique_id} - Memory size after marking: {len(memory)}")
    
    # Test filtering
    new_jobs = filter_new_jobs(test_jobs, memory)
    logw("info", f"{unique_id} - New jobs after filtering: {len(new_jobs)}")
    
    return len(new_jobs) == 0

if __name__ == "__main__":
    # Run the main function
    main()
    
    # Uncomment the line below to test email functionality without scraping
    # test_email_functionality()
    
    # Uncomment the line below to test memory functionality
    # test_memory_functionality()