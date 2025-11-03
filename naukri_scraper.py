############################################################### naukri_scraper.py ######################################################

import os
import time
import settings
from logs import logw
from stamp import Stamp
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

# Import the memory manager for relevance check
import memory_manager
#from email_sender import send_job_email  # Import the email function

def login(page, username, password):
    """Handles the login process on Naukri.com."""
    timestamp = Stamp()
    logw("info", f"{timestamp} - Logging into Naukri.com...")
    
    try:
        page.goto("https://login.naukri.com/", timeout=60000)
        
        USERNAME_LOCATOR = page.locator("input#usernameField")
        PASSWORD_LOCATOR = page.get_by_placeholder("Enter Password") 
        LOGIN_BUTTON_SELECTOR = page.get_by_role("button", name="Login", exact=True)
        
        USERNAME_LOCATOR.wait_for(state="visible", timeout=30000) 
        logw("info", f"{timestamp} - Proceeding to fill credentials.")

        USERNAME_LOCATOR.fill(username)
        PASSWORD_LOCATOR.fill(password)
        LOGIN_BUTTON_SELECTOR.click()

        # Wait for a key dashboard element after login
        page.wait_for_selector(
            "img[alt='Naukri Logo'], button:has-text('View profile')", 
            timeout=20000
        )
        logw("info", f"{timestamp} - Login successful!")
        return True
        
    except PlaywrightTimeoutError as e:
        logw("error", f"{timestamp} - Timeout waiting for login/dashboard elements. Error: {e}")
        page.screenshot(path="login_error_screenshot.png")
        return False
    except Exception as e:
        logw("error", f"{timestamp} - An unexpected error occurred during login: {e}")
        return False

def update_resume(page, resume_path):
    """Navigates to the profile and updates the resume."""
    timestamp = Stamp()
    logw("info", f"{timestamp} - Navigating to profile to update resume...")
    
    try:
        # 1. Go to the main profile page
        page.goto("https://www.naukri.com/mnjuser/profile", timeout=45000)
        
        # 2. Wait for the "Update Resume" file input element to be present
        # This input is often hidden, but it's what we need to target.
        resume_input_selector = "input#attachResume"
        resume_input = page.locator(resume_input_selector)
        
        # We wait for it to be 'attached' or 'present' in the DOM, not necessarily visible
        resume_input.wait_for(state="attached", timeout=20000)
        
        # 3. Check if the file path exists locally
        if not os.path.exists(resume_path):
            logw("error", f"{timestamp} - Resume file not found at path: {resume_path}")
            logw("error", f"{timestamp} - Please check the 'RESUME_FILE_PATH' in settings.py")
            return False
            
        logw("info", f"{timestamp} - Found resume input. Uploading file: {resume_path}")
        
        # 4. Set the file input
        resume_input.set_input_files(resume_path)
        
        # 5. Wait for the "success" message (toast)
        # Naukri shows a success toast: "Resume has been successfully updated"
        success_locator = page.locator("div.toast-message:has-text('Resume has been successfully updated')")
        success_locator.wait_for(state="visible", timeout=30000)
        
        logw("info", f"{timestamp} - Resume update successful! (Confirmed by success message)")
        
        # 6. Wait a moment for things to settle before moving on
        time.sleep(3)
        return True
        
    except PlaywrightTimeoutError as e:
        logw("error", f"{timestamp} - Timeout during resume update: {e}")
        logw("warning", f"{timestamp} - Could not verify resume update success. Continuing...")
        page.screenshot(path="resume_update_timeout_error.png")
        return False
    except Exception as e:
        logw("error", f"{timestamp} - An unexpected error occurred during resume update: {e}")
        logw("warning", f"{timestamp} - Could not verify resume update success. Continuing...")
        page.screenshot(path="resume_update_generic_error.png")
        return False

def scrape_jobs_for_keyword(page, keyword):
    """
    Constructs a highly filtered URL including Position, Experience, Location, Salary, and Freshness,
    navigates to it, and scrapes the top 20 relevant jobs.
    """
    timestamp = Stamp()
    filters = settings.JOB_FILTERS
    relevant_jobs = []

    # --- URL CONSTRUCTION ---
    search_keyword_slug = keyword.replace(' ', '-').lower()
    
    # Get the common minimum experience value
    min_exp = filters.get('min_experience_years', 0)

    # 1. Primary Experience parameter (exp=1)
    exp_param = f"exp={min_exp}"
    
    # 2. Location parameters (l=gurugram%2Cnoida%2C...)
    all_locations = [loc.replace(' ', '-').lower() for loc in filters.get('locations', [])]
    
    # A. Use the first location in the path for primary filtering (e.g., -in-gurugram)
    path_location_slug = ""
    if all_locations:
        # Use the first location in the URL path (Naukri convention for single location path)
        path_location_slug = f"-in-{all_locations[0]}"
        
    # B. Use ALL locations in the query string (l=...) to activate the multi-location filter
    location_param = f"l={'%2C'.join(all_locations)}" if all_locations else ""

    # 3. Salary parameter (ctcmin=4)
    salary_param = f"ctcmin={filters.get('min_salary_lacs', 0)}"
    
    # 4. Freshness parameter (d=7 for last 7 days)
    freshness_param = f"d={filters.get('freshness_days', 0)}"
    
    # 5. Secondary Experience parameter (experience=2) - ADDED to match the exact URL structure
    experience_param = f"experience={min_exp}"

    # Combine all parameters for the query string
    # Ensure the order is consistent with the example: exp, l, ctcmin, d, experience
    query_params = [p for p in [exp_param, location_param, salary_param, freshness_param, experience_param] if p]
    query_string = "&".join(query_params)
    
    # Build the final URL (Path includes keyword and primary location slug)
    url_base = f"https://www.naukri.com/{search_keyword_slug}-jobs{path_location_slug}"
    
    # Append query string
    search_url = f"{url_base}?{query_string}" if query_string else url_base
    
    logw("info", f"{timestamp} - Constructed Filtered URL: {search_url}")
    # --- END URL CONSTRUCTION ---

    try:
        page.goto(search_url, timeout=45000)
        logw("info", f"{timestamp} - Navigated to search results for: {keyword}.")
    except Exception as e:
        logw("error", f"{timestamp} - Failed to navigate. Skipping. Error: {e}")
        return relevant_jobs

    try:
        # Wait for job list to appear, confirming the search was successful
        page.wait_for_selector("div.srp-jobtuple-wrapper", timeout=15000)
    except Exception as e:
        logw("error", f"{timestamp} - Failed to wait for job list after navigation for {keyword}. Continuing with current results. Error: {e}")
        
    job_listings = page.locator("div.srp-jobtuple-wrapper").all()
    logw("info", f"{timestamp} - Found {len(job_listings)} job listings after comprehensive URL filtering.")

    jobs_processed_count = 0
    for job in job_listings:
        # *** CHANGED: Process more jobs (e.g., 20) to get a larger pool ***
        if jobs_processed_count >= 20:
            logw("info", f"{timestamp} - Processed top {jobs_processed_count} jobs. Moving to next keyword.")
            break
            
        try:
            title_locator = job.locator("a.title")
            company_locator = job.locator("a.comp-name")
            
            title = title_locator.inner_text().strip()
            company = company_locator.inner_text().strip()
            link = title_locator.get_attribute("href")
            
            # --- IMPROVED Description Extraction Logic ---
            description = "Description not available."
            try:
                # Try multiple description selectors that Naukri uses
                description_selectors = [
                    "div.job-desc",
                    "span.desc",
                    "div.srp-desc", 
                    "li.job-description",
                    "div.description"
                ]
                
                for selector in description_selectors:
                    try:
                        desc_element = job.locator(selector)
                        if desc_element.is_visible(timeout=2000):
                            temp_desc = desc_element.inner_text(timeout=2000).strip()
                            if temp_desc and len(temp_desc) > 20:  # Ensure meaningful content
                                description = temp_desc
                                logw("info", f"{timestamp} - Extracted description for '{title}' using selector: {selector}")
                                break
                    except:
                        continue
                
                # If still no description, try clicking on the job to get detailed view
                if description == "Description not available.":
                    try:
                        logw("info", f"{timestamp} - Trying detailed view for '{title}'")
                        # Save current page context
                        original_tab = page
                        
                        # Open job in new tab
                        with page.context.expect_page() as new_page_info:
                            title_locator.click(modifiers=["Control"])
                        new_page = new_page_info.value
                        
                        # Wait for new page to load
                        new_page.wait_for_load_state()
                        
                        # Try to get detailed description
                        detailed_desc_selectors = [
                            "div.details",
                            "div.job-desc",
                            "section.job-desc",
                            "div.description"
                        ]
                        
                        for selector in detailed_desc_selectors:
                            try:
                                detailed_desc = new_page.locator(selector)
                                if detailed_desc.is_visible(timeout=3000):
                                    temp_desc = detailed_desc.inner_text(timeout=3000).strip()
                                    if temp_desc and len(temp_desc) > 20:
                                        description = temp_desc
                                        logw("info", f"{timestamp} - Extracted detailed description for '{title}'")
                                        break
                            except:
                                continue
                        
                        # Close the new tab
                        new_page.close()
                        
                    except Exception as e:
                        logw("warning", f"{timestamp} - Could not get detailed description for '{title}': {e}")
                        
            except Exception as e:
                logw("error", f"{timestamp} - Error during description extraction for '{title}': {e}")
            # --- End Description Extraction ---

            if not link.startswith('http'):
                 link = 'https://www.naukri.com' + link

            job_details = f"Title: {title}\nCompany: {company}\nDescription: {description}"
            
            # Use the external memory_manager for relevance check
            if memory_manager.is_job_relevant(job_details):
                logw("info", f"{timestamp} - Job is relevant. Queuing for email.")
                relevant_jobs.append({
                    'title': title,
                    'company': company,
                    'description': description,
                    'link': link
                })
            else:
                logw("info", f"{timestamp} - Job is not relevant. Skipping.")
                
        except Exception as e:
            logw("error", f"{timestamp} - Could not process a job listing. Skipping. Error: {e}")
            continue
        
        jobs_processed_count += 1
        
    return relevant_jobs