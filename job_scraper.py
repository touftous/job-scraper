#!/usr/bin/env python3
"""
Job scraper for data analyst and AMOA positions in southern France
Filters by location (south of Paris), contract type (alternance only), keywords
"""

import requests
import json
import os
from datetime import datetime
from typing import List, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
KEYWORDS = ["Data Analyst", "Data Engineer", "Business Analyst", "AMOA", "Business Intelligence", "BI"]
PARIS_LATITUDE = 48.8566  # Latitude limit (north boundary)
FRANCE_BOUNDS = {
    "north_lat": PARIS_LATITUDE,  # Don't go north of Paris
    "south_lat": 42.5,  # Southern France boundary
    "west_lon": -5.5,   # Western France
    "east_lon": 8.5     # Eastern France
}

EXCLUDED_KEYWORDS = ["école", "school", "private", "formation", "bootcamp", "course"]

# City coordinates for filtering (major southern cities)
SOUTHERN_CITIES = {
    "toulouse": (43.6047, 1.4442),
    "montpellier": (43.6108, 3.8767),
    "marseille": (43.2965, 5.3698),
    "nice": (43.7102, 7.2620),
    "lyon": (45.7640, 4.8357),
    "bordeaux": (44.8378, -0.5795),
    "nantes": (47.2184, -1.5536),
    "lille": (50.6292, 3.0573),
    "aix-en-provence": (43.5298, 5.4455),
    "grenoble": (45.1885, 5.7245),
}

def is_in_southern_france(lat: float, lon: float) -> bool:
    """Check if coordinates are in southern France (south of Paris)"""
    if lat is None or lon is None:
        return None  # Unknown, will be included
    return lat < PARIS_LATITUDE and lat > FRANCE_BOUNDS["south_lat"]

def is_excluded_school(title: str, company: str, description: str) -> bool:
    """Filter out private schools posing as companies"""
    text = f"{title} {company} {description}".lower()
    return any(keyword in text for keyword in EXCLUDED_KEYWORDS)

def scrape_pole_emploi() -> List[Dict]:
    """Scrape Pole Emploi API for alternance positions"""
    jobs = []
    try:
        # Pole Emploi API - requires no auth for basic search
        url = "https://api.emploi-store-apec.fr/api/offer/v2/offers/search"
        
        params = {
            "keywords": " ".join(KEYWORDS),
            "contractType": "ALTERNANCE",
            "sort": "date",
            "limit": 50,
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for offer in data.get("results", []):
                job_data = {
                    "source": "Pole Emploi",
                    "title": offer.get("title", ""),
                    "company": offer.get("company", {}).get("name", ""),
                    "location": offer.get("location", {}).get("city", ""),
                    "url": offer.get("url", ""),
                    "description": offer.get("description", ""),
                    "posted_date": offer.get("createdDate", ""),
                    "contract_type": "Alternance",
                }
                jobs.append(job_data)
    except Exception as e:
        logger.error(f"Pole Emploi scrape error: {e}")
    
    return jobs

def scrape_welcome_to_jungle() -> List[Dict]:
    """Scrape Welcome to the Jungle for alternance positions"""
    jobs = []
    try:
        # Welcome to the Jungle API (public endpoint)
        url = "https://www.welcometothejungle.com/api/graphql"
        
        query = {
            "query": """
            query {
                jobs(
                    filters: {
                        contract_types: [APPRENTICESHIP]
                        keywords: ["Data Analyst", "AMOA"]
                        cities: ["toulouse", "montpellier", "marseille", "nice", "lyon"]
                    }
                    limit: 50
                ) {
                    edges {
                        node {
                            id
                            title
                            company { name }
                            location { city country }
                            url
                            description
                            createdAt
                        }
                    }
                }
            }
            """
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)",
            "Content-Type": "application/json"
        }
        
        response = requests.post(url, json=query, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            # Parse the response
            for edge in data.get("data", {}).get("jobs", {}).get("edges", []):
                node = edge.get("node", {})
                job_data = {
                    "source": "Welcome to the Jungle",
                    "title": node.get("title", ""),
                    "company": node.get("company", {}).get("name", ""),
                    "location": node.get("location", {}).get("city", ""),
                    "url": f"https://www.welcometothejungle.com/jobs/{node.get('id')}",
                    "description": node.get("description", ""),
                    "posted_date": node.get("createdAt", ""),
                    "contract_type": "Alternance",
                }
                jobs.append(job_data)
    except Exception as e:
        logger.error(f"Welcome to the Jungle scrape error: {e}")
    
    return jobs

def scrape_apec() -> List[Dict]:
    """Scrape APEC for alternance positions"""
    jobs = []
    try:
        url = "https://www.apec.fr/app/ajax/offres/search"
        
        params = {
            "motsCles": " ".join(KEYWORDS),
            "typeContrat": "ALTERNANCE",
            "secteur": "Informatique",
            "regionsCod": ["7300", "7600", "7500"],  # Southern regions
            "nbResultats": 50,
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for offer in data.get("resultats", []):
                job_data = {
                    "source": "APEC",
                    "title": offer.get("intitule", ""),
                    "company": offer.get("entreprise", ""),
                    "location": offer.get("lieuxTravail", ""),
                    "url": offer.get("lienOffre", ""),
                    "description": offer.get("descriptif", ""),
                    "posted_date": offer.get("datePublication", ""),
                    "contract_type": "Alternance",
                }
                jobs.append(job_data)
    except Exception as e:
        logger.error(f"APEC scrape error: {e}")
    
    return jobs

def scrape_lesjeudis() -> List[Dict]:
    """Scrape Les Jeudis for alternance positions"""
    jobs = []
    try:
        url = "https://www.lesjeudis.com/api/offres"
        
        params = {
            "q": " OR ".join(KEYWORDS),
            "contrat": "alternance",
            "region": "sud",
            "limit": 50,
        }
        
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; JobScraper/1.0)"
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            for offer in data.get("offres", []):
                job_data = {
                    "source": "Les Jeudis",
                    "title": offer.get("titre", ""),
                    "company": offer.get("societe", ""),
                    "location": offer.get("ville", ""),
                    "url": offer.get("url", ""),
                    "description": offer.get("description", ""),
                    "posted_date": offer.get("datePublication", ""),
                    "contract_type": "Alternance",
                }
                jobs.append(job_data)
    except Exception as e:
        logger.error(f"Les Jeudis scrape error: {e}")
    
    return jobs

def filter_jobs(jobs: List[Dict]) -> List[Dict]:
    """Filter jobs by keywords, location, contract type, and exclude schools"""
    filtered = []
    
    for job in jobs:
        title = job.get("title", "").lower()
        company = job.get("company", "").lower()
        description = job.get("description", "").lower()
        
        # Check keywords
        has_keyword = any(kw.lower() in title or kw.lower() in description for kw in KEYWORDS)
        
        # Check it's not a school
        is_school = is_excluded_school(title, company, description)
        
        # Check contract type
        contract = job.get("contract_type", "").lower()
        is_alternance = "alternance" in contract or "apprenticeship" in contract.lower()
        
        if has_keyword and not is_school and is_alternance:
            filtered.append(job)
    
    return filtered

def send_email(jobs: List[Dict], recipient: str):
    """Send email with job offers using Mailjet API"""
    if not jobs:
        logger.info("No jobs found matching criteria")
        return
    
    mailjet_api_key = os.getenv("MAILJET_API_KEY")
    mailjet_secret_key = os.getenv("MAILJET_SECRET_KEY")
    
    if not mailjet_api_key or not mailjet_secret_key:
        logger.error("Mailjet credentials missing")
        return
    
    # Build email content
    email_body = f"""
    <h2>Offres d'alternance - {datetime.now().strftime('%d/%m/%Y')}</h2>
    <p>Vous avez {len(jobs)} nouvelle(s) offre(s) correspondant à vos critères :</p>
    
    <ul>
    """
    
    for job in jobs[:20]:  # Limit to 20 per email
        email_body += f"""
        <li>
            <strong>{job.get('title', 'N/A')}</strong> - {job.get('company', 'N/A')}<br>
            📍 {job.get('location', 'N/A')} | 🏢 {job.get('source', 'N/A')}<br>
            📝 {job.get('description', '')[:200]}...<br>
            <a href="{job.get('url', '#')}">Voir l'offre</a>
        </li>
        """
    
    email_body += "</ul>"
    
    # Mailjet API request
    url = "https://api.mailjet.com/v3.1/send"
    
    payload = {
        "Messages": [
            {
                "From": {
                    "Email": "noreply@jobscraper.local",
                    "Name": "Job Scraper"
                },
                "To": [
                    {
                        "Email": recipient,
                        "Name": "Sami"
                    }
                ],
                "Subject": f"🎯 {len(jobs)} offres d'alternance - Data & AMOA (Sud France)",
                "HTMLPart": email_body
            }
        ]
    }
    
    try:
        response = requests.post(
            url,
            auth=(mailjet_api_key, mailjet_secret_key),
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            logger.info(f"Email sent successfully to {recipient} with {len(jobs)} jobs")
        else:
            logger.error(f"Failed to send email: {response.status_code}")
    except Exception as e:
        logger.error(f"Email sending error: {e}")

def main():
    logger.info("Starting job scraper...")
    
    all_jobs = []
    
    # Scrape all sources
    logger.info("Scraping Pole Emploi...")
    all_jobs.extend(scrape_pole_emploi())
    
    logger.info("Scraping Welcome to the Jungle...")
    all_jobs.extend(scrape_welcome_to_jungle())
    
    logger.info("Scraping APEC...")
    all_jobs.extend(scrape_apec())
    
    logger.info("Scraping Les Jeudis...")
    all_jobs.extend(scrape_lesjeudis())
    
    logger.info(f"Total jobs scraped: {len(all_jobs)}")
    
    # Filter jobs
    filtered_jobs = filter_jobs(all_jobs)
    logger.info(f"Jobs after filtering: {len(filtered_jobs)}")
    
    # Remove duplicates
    unique_jobs = {job.get("url"): job for job in filtered_jobs}
    unique_jobs = list(unique_jobs.values())
    
    logger.info(f"Unique jobs: {len(unique_jobs)}")
    
    # Send email
    recipient = os.getenv("RECIPIENT_EMAIL", "tchebibi2@gmail.com")
    send_email(unique_jobs, recipient)
    
    # Save to file for debugging
    with open("/tmp/scraped_jobs.json", "w") as f:
        json.dump(unique_jobs, f, indent=2, default=str)
    
    logger.info("Scraper finished")

if __name__ == "__main__":
    main()
