"""
Bulk Email Enrichment Script using Hunter.io

Enriches existing leads with email addresses from their websites.
"""

import asyncio
import aiohttp
import os
import sys
from typing import Optional, List
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.models import Lead, EmailConfidence
from config.config import Settings

# Configuration
settings = Settings()
HUNTER_IO_API_KEY = os.getenv("HUNTER_IO_API_KEY", "YOUR_HUNTER_API_KEY")
HUNTER_API_BASE = "https://api.hunter.io/v2"

# Database setup
engine = create_engine(settings.database.url)
SessionLocal = sessionmaker(bind=engine)


async def extract_domain(website: Optional[str]) -> Optional[str]:
    """Extract domain from website URL."""
    if not website:
        return None
    
    # Remove protocol
    domain = website.replace("https://", "").replace("http://", "")
    # Remove www
    domain = domain.replace("www.", "")
    # Remove path
    domain = domain.split("/")[0]
    # Remove port
    domain = domain.split(":")[0]
    
    return domain if domain else None


async def find_email_hunter(
    session: aiohttp.ClientSession,
    domain: str,
    company_name: Optional[str] = None
) -> tuple[Optional[str], Optional[str], float]:
    """
    Find email using Hunter.io domain search API.
    
    Returns: (email, sources, confidence_score)
    """
    try:
        params = {
            "domain": domain,
            "api_key": HUNTER_IO_API_KEY,
            "limit": 10,
        }
        
        async with session.get(
            f"{HUNTER_API_BASE}/domain-search",
            params=params,
            timeout=aiohttp.ClientTimeout(total=10)
        ) as response:
            if response.status != 200:
                print(f"   ⚠️ Hunter.io error: {response.status}")
                return None, None, 0.0
            
            data = await response.json()
            
            if not data.get("data", {}).get("emails"):
                print(f"   ❌ No emails found for domain")
                return None, None, 0.0
            
            # Get first email (usually most relevant)
            email_data = data["data"]["emails"][0]
            email = email_data.get("value")
            confidence = email_data.get("confidence", 0)
            sources = email_data.get("sources", [])
            
            if email:
                source_names = ", ".join([s.get("domain", "unknown") for s in sources[:2]])
                print(f"   ✅ Found: {email} (confidence: {confidence}%, sources: {source_names})")
                return email, source_names, confidence
            
            return None, None, 0.0
            
    except asyncio.TimeoutError:
        print(f"   ⏱️ Timeout calling Hunter.io")
        return None, None, 0.0
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return None, None, 0.0


async def enrich_lead(
    session: aiohttp.ClientSession,
    lead: Lead,
    db: Session,
    skip_if_exists: bool = True
) -> bool:
    """
    Enrich a single lead with email information.
    
    Returns: True if enriched, False otherwise
    """
    # Skip if already has email
    if skip_if_exists and lead.email_found:
        print(f"📧 {lead.company_name}: Already has email ({lead.email_found})")
        return False
    
    # Extract domain from website
    domain = await extract_domain(lead.website)
    
    if not domain:
        print(f"🔗 {lead.company_name}: No website to enrich")
        return False
    
    print(f"🔍 {lead.company_name}: Searching for email ({domain})...")
    
    # Find email
    email, sources, confidence = await find_email_hunter(session, domain, lead.company_name)
    
    if email:
        # Update lead
        lead.email_found = email
        
        # Set confidence level
        if confidence >= 80:
            lead.email_confidence = EmailConfidence.HIGH
        elif confidence >= 50:
            lead.email_confidence = EmailConfidence.MEDIUM
        else:
            lead.email_confidence = EmailConfidence.LOW
        
        # Update database
        db.commit()
        return True
    
    return False


async def enrich_all_leads(
    batch_size: int = 5,
    skip_if_exists: bool = True,
    limit: Optional[int] = None
):
    """
    Enrich all leads with emails from Hunter.io.
    
    Args:
        batch_size: Number of parallel requests
        skip_if_exists: Skip leads that already have emails
        limit: Maximum number of leads to enrich
    """
    db = SessionLocal()
    
    try:
        # Get leads to enrich
        query = db.query(Lead)
        
        if skip_if_exists:
            query = query.filter(Lead.email_found.is_(None))
        
        if limit:
            query = query.limit(limit)
        
        leads = query.all()
        total = len(leads)
        
        print(f"\n🚀 Starting email enrichment for {total} leads...")
        print(f"📊 API Key: {HUNTER_IO_API_KEY[:20]}...")
        print(f"⚙️ Batch Size: {batch_size}")
        print("=" * 80)
        
        enriched_count = 0
        failed_count = 0
        
        async with aiohttp.ClientSession() as session:
            # Process in batches
            for i in range(0, total, batch_size):
                batch = leads[i:i+batch_size]
                
                print(f"\n📦 Processing batch {i//batch_size + 1}/{(total + batch_size - 1)//batch_size}")
                
                # Process batch concurrently
                tasks = [
                    enrich_lead(session, lead, db, skip_if_exists)
                    for lead in batch
                ]
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Count results
                for result in results:
                    if isinstance(result, bool) and result:
                        enriched_count += 1
                    elif isinstance(result, Exception):
                        print(f"   ❌ Error: {str(result)}")
                        failed_count += 1
                
                # Small delay between batches to avoid rate limiting
                if i + batch_size < total:
                    await asyncio.sleep(2)
        
        print("\n" + "=" * 80)
        print(f"✅ Email Enrichment Complete!")
        print(f"📊 Total processed: {total}")
        print(f"✅ Successfully enriched: {enriched_count}")
        print(f"❌ Failed: {failed_count}")
        print(f"📧 Skip existing: {skip_if_exists}")
        
    except Exception as e:
        print(f"\n❌ Error during enrichment: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        db.close()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Enrich leads with emails using Hunter.io")
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Maximum number of leads to enrich"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=5,
        help="Number of parallel requests (default: 5)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-enrich even if email already exists"
    )
    
    args = parser.parse_args()
    
    # Run enrichment
    asyncio.run(enrich_all_leads(
        batch_size=args.batch_size,
        skip_if_exists=not args.force,
        limit=args.limit
    ))
