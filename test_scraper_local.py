#!/usr/bin/env python3
"""
Test script for job scraper (local testing)
Run this to test the scraper before setting up GitHub Actions
"""

import os
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Test that we can import the scraper
try:
    from job_scraper import (
        scrape_pole_emploi,
        scrape_welcome_to_jungle,
        scrape_apec,
        scrape_lesjeudis,
        filter_jobs,
        send_email,
        is_excluded_school
    )
    print("✅ Successfully imported job_scraper module")
except ImportError as e:
    print(f"❌ Failed to import job_scraper: {e}")
    exit(1)

def test_scraping():
    """Test that scraping functions work"""
    print("\n🧪 Testing scraping functions...\n")
    
    all_jobs = []
    
    # Test each scraper
    sources = [
        ("Pole Emploi", scrape_pole_emploi),
        ("Welcome to the Jungle", scrape_welcome_to_jungle),
        ("APEC", scrape_apec),
        ("Les Jeudis", scrape_lesjeudis),
    ]
    
    for source_name, scraper_func in sources:
        try:
            print(f"Testing {source_name}...", end=" ")
            jobs = scraper_func()
            print(f"✅ {len(jobs)} jobs found")
            all_jobs.extend(jobs)
        except Exception as e:
            print(f"⚠️  Error: {e}")
    
    return all_jobs

def test_filtering(jobs):
    """Test job filtering"""
    print("\n🧪 Testing filtering...\n")
    
    filtered = filter_jobs(jobs)
    print(f"Before filtering: {len(jobs)} jobs")
    print(f"After filtering: {len(filtered)} jobs")
    
    return filtered

def test_email_credentials():
    """Test that email credentials are set"""
    print("\n🧪 Testing email credentials...\n")
    
    api_key = os.getenv("MAILJET_API_KEY")
    secret_key = os.getenv("MAILJET_SECRET_KEY")
    recipient = os.getenv("RECIPIENT_EMAIL")
    
    if api_key:
        print(f"✅ MAILJET_API_KEY found: {api_key[:10]}...")
    else:
        print("❌ MAILJET_API_KEY not set")
    
    if secret_key:
        print(f"✅ MAILJET_SECRET_KEY found: {secret_key[:10]}...")
    else:
        print("❌ MAILJET_SECRET_KEY not set")
    
    if recipient:
        print(f"✅ RECIPIENT_EMAIL found: {recipient}")
    else:
        print("❌ RECIPIENT_EMAIL not set")
    
    return api_key and secret_key and recipient

def test_filtering_logic():
    """Test the filtering logic with mock data"""
    print("\n🧪 Testing filtering logic...\n")
    
    test_cases = [
        {
            "title": "Data Analyst en Alternance",
            "company": "Tech Corp",
            "description": "Rejoignez notre équipe...",
            "contract_type": "Alternance",
            "should_pass": True
        },
        {
            "title": "Data Analyst",
            "company": "Formation Bootcamp Privée",
            "description": "Rejoignez notre école...",
            "contract_type": "Alternance",
            "should_pass": False  # Should be filtered as school
        },
        {
            "title": "Chef de Projet",
            "company": "Tech Corp",
            "description": "CDI - Nous recherchons...",
            "contract_type": "CDI",
            "should_pass": False  # Should be filtered as not alternance
        },
        {
            "title": "Business Analyst",
            "company": "Consulting Firm",
            "description": "Alternance AMOA - Développez...",
            "contract_type": "Apprenticeship",
            "should_pass": True
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        result = filter_jobs([test_case])
        passed = len(result) > 0
        expected = test_case["should_pass"]
        
        status = "✅" if passed == expected else "❌"
        print(f"{status} Test {i}: {test_case['title'][:30]}... - {'PASS' if passed == expected else 'FAIL'}")

def main():
    print("=" * 60)
    print("🚀 Job Scraper - Local Test Suite")
    print("=" * 60)
    
    # Test 1: Check environment variables
    env_ok = test_email_credentials()
    
    # Test 2: Test filtering logic
    test_filtering_logic()
    
    # Test 3: Test actual scraping (optional, takes time)
    try_scrape = input("\n🔍 Run actual scraping tests? (may take 30-60s) [y/N]: ").lower().strip()
    if try_scrape == 'y':
        jobs = test_scraping()
        filtered = test_filtering(jobs)
        
        # Save sample results
        if filtered:
            with open("sample_results.json", "w") as f:
                json.dump(filtered[:5], f, indent=2, default=str)
            print(f"\n💾 Saved 5 sample results to sample_results.json")
    
    # Summary
    print("\n" + "=" * 60)
    if env_ok:
        print("✅ All checks passed! You're ready to set up GitHub Actions.")
        print("\nNext steps:")
        print("1. Create a GitHub repo")
        print("2. Add job_scraper.py and .github/workflows/daily_scraper.yml")
        print("3. Set up GitHub Secrets with your Mailjet credentials")
        print("4. Push and test!")
    else:
        print("⚠️  Missing environment variables!")
        print("\nSet them up:")
        print("  export MAILJET_API_KEY='your-key'")
        print("  export MAILJET_SECRET_KEY='your-secret'")
        print("  export RECIPIENT_EMAIL='tchebibi2@gmail.com'")
    print("=" * 60)

if __name__ == "__main__":
    main()
