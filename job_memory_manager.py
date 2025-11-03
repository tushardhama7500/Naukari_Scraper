import json
import os
from datetime import datetime, timedelta
import settings
from logs import logw
from stamp import Stamp

def load_sent_jobs():
    """Load the sent jobs memory from JSON file."""
    unique_id = Stamp()
    try:
        if not os.path.exists(settings.JOB_MEMORY_FILE):
            return {}
        
        with open(settings.JOB_MEMORY_FILE, 'r', encoding='utf-8') as f:
            memory = json.load(f)
            
        # Clean up old jobs (older than retention days)
        cleaned_memory = cleanup_old_jobs(memory)
        if len(memory) != len(cleaned_memory):
            save_sent_jobs(cleaned_memory)
            logw("info", f"{unique_id} - Cleaned up {len(memory) - len(cleaned_memory)} old jobs from memory")
            
        return cleaned_memory
        
    except Exception as e:
        logw("error", f"{unique_id} - Could not load job memory file: {e}")
        return {}

def save_sent_jobs(memory):
    """Save the sent jobs memory to JSON file."""
    unique_id = Stamp()
    try:
        with open(settings.JOB_MEMORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(memory, f, indent=2, ensure_ascii=False)
        logw("info", f"{unique_id} - Saved {len(memory)} jobs to memory file")
    except Exception as e:
        logw("error", f"{unique_id} - Could not save job memory file: {e}")

def cleanup_old_jobs(memory):
    """Remove jobs older than retention period."""
    unique_id = Stamp()
    retention_days = settings.JOB_MEMORY_RETENTION_DAYS
    cutoff_date = datetime.now() - timedelta(days=retention_days)
    
    cleaned_memory = {}
    removed_count = 0
    
    for job_id, job_data in memory.items():
        sent_date = datetime.fromisoformat(job_data['sent_date'])
        if sent_date >= cutoff_date:
            cleaned_memory[job_id] = job_data
        else:
            removed_count += 1
            
    if removed_count > 0:
        logw("info", f"{unique_id} - Removed {removed_count} jobs older than {retention_days} days")
        
    return cleaned_memory

def is_job_already_sent(job_link, memory):
    """Check if a job has already been sent."""
    # Use the job link as unique identifier
    job_id = job_link
    return job_id in memory

def mark_jobs_as_sent(jobs, memory):
    """Mark jobs as sent in memory with current timestamp."""
    unique_id = Stamp()
    current_time = datetime.now().isoformat()
    
    for job in jobs:
        job_id = job['link']
        memory[job_id] = {
            'title': job['title'],
            'company': job['company'],
            'sent_date': current_time
        }
    
    logw("info", f"{unique_id} - Marked {len(jobs)} jobs as sent in memory")
    return memory

def filter_new_jobs(jobs, memory):
    """Filter out jobs that have already been sent."""
    unique_id = Stamp()
    new_jobs = []
    
    for job in jobs:
        if not is_job_already_sent(job['link'], memory):
            new_jobs.append(job)
        else:
            logw("info", f"{unique_id} - Job already sent: {job['title']} at {job['company']}")
    
    logw("info", f"{unique_id} - Found {len(new_jobs)} new jobs out of {len(jobs)} total")
    return new_jobs

def get_new_jobs_to_send(all_relevant_jobs, memory):
    """Get only new jobs that haven't been sent, limited to MAX_JOBS_TO_SEND."""
    unique_id = Stamp()
    
    # Filter out already sent jobs
    new_jobs = filter_new_jobs(all_relevant_jobs, memory)
    
    # Limit to max jobs to send
    jobs_to_send = new_jobs[:settings.MAX_JOBS_TO_SEND]
    
    if len(new_jobs) > settings.MAX_JOBS_TO_SEND:
        logw("info", f"{unique_id} - Limiting to {settings.MAX_JOBS_TO_SEND} new jobs (found {len(new_jobs)} total new jobs)")
    else:
        logw("info", f"{unique_id} - Sending all {len(jobs_to_send)} new jobs")
    
    return jobs_to_send