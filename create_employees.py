"""
Create employee user accounts for Triverse Solutions LeadGen
This script creates accounts for Shruti Jadhav and Pratiksha Kharat
"""

import asyncio
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app import models, crud, schemas
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_employee_users():
    """Create employee user accounts"""
    
    # Create tables if they don't exist
    models.Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Employee 1: Shruti Jadhav
        shruti_email = "shruti.jadhav@triversesolutions.com"
        existing_shruti = crud.get_user_by_email(db, shruti_email)
        
        if existing_shruti:
            print(f"✓ User already exists: {shruti_email}")
        else:
            shruti_user = schemas.UserCreate(
                email=shruti_email,
                password="Triverse@2025",
                name="Shruti Jadhav",
                role="Operator"
            )
            db_shruti = crud.create_user(db, shruti_user)
            print(f"✅ Created user: {db_shruti.email}")
            print(f"   Email (for login): {db_shruti.email}")
            print(f"   Password: Triverse@2025")
            print(f"   Role: {db_shruti.role}")
        
        # Employee 2: Pratiksha Kharat
        pratiksha_email = "pratiksha.kharat@triversesolutions.com"
        existing_pratiksha = crud.get_user_by_email(db, pratiksha_email)
        
        if existing_pratiksha:
            print(f"✓ User already exists: {pratiksha_email}")
        else:
            pratiksha_user = schemas.UserCreate(
                email=pratiksha_email,
                password="Triverse@2025",
                name="Pratiksha Kharat",
                role="Operator"
            )
            db_pratiksha = crud.create_user(db, pratiksha_user)
            print(f"✅ Created user: {db_pratiksha.email}")
            print(f"   Email (for login): {db_pratiksha.email}")
            print(f"   Password: Triverse@2025")
            print(f"   Role: {db_pratiksha.role}")
            db_pratiksha = crud.create_user(db, pratiksha_user)
            print(f"✅ Created user: {db_pratiksha.email}")
            print(f"   Username: pratiksha.kharat")
            print(f"   Password: Triverse@2025")
            print(f"   Role: {db_pratiksha.role}")
        
        print("\n" + "="*60)
        print("🎉 EMPLOYEE ACCOUNTS CREATED SUCCESSFULLY!")
        print("="*60)
        print("\n📋 LOGIN CREDENTIALS:")
        print("\n👤 SHRUTI JADHAV:")
        print("   Email: shruti.jadhav@triversesolutions.com")
        print("   Password: Triverse@2025")
        print("\n👤 PRATIKSHA KHARAT:")
        print("   Email: pratiksha.kharat@triversesolutions.com")
        print("   Password: Triverse@2025")
        print("\n🌐 Access URL: http://localhost:3000/login")
        print("   (or your deployed URL)")
        print("\n⚠️  IMPORTANT: Ask employees to change their passwords after first login!")
        print("="*60)
        
    except Exception as e:
        print(f"❌ Error creating users: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_employee_users()
