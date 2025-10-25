"""
Script to create an admin user.

Usage:
    python -m app.scripts.create_admin
"""

import sys
from getpass import getpass

from app.database import SessionLocal
from app import crud, schemas, models


def create_admin_user():
    """Create an admin user interactively."""
    print("=" * 50)
    print("VOK LeadGen - Create Admin User")
    print("=" * 50)
    print()
    
    db = SessionLocal()
    
    try:
        # Get user input
        name = input("Enter admin name: ").strip()
        if not name:
            print("❌ Name cannot be empty")
            return
        
        email = input("Enter admin email: ").strip()
        if not email or '@' not in email:
            print("❌ Invalid email address")
            return
        
        # Check if user already exists
        existing_user = crud.get_user_by_email(db, email=email)
        if existing_user:
            print(f"❌ User with email '{email}' already exists")
            return
        
        password = getpass("Enter password (min 8 characters): ")
        if len(password) < 8:
            print("❌ Password must be at least 8 characters")
            return
        
        if len(password) > 72:
            print("❌ Password must be 72 characters or less (bcrypt limitation)")
            return
        
        password_confirm = getpass("Confirm password: ")
        if password != password_confirm:
            print("❌ Passwords do not match")
            return
        
        # Create admin user
        user_data = schemas.UserCreate(
            name=name,
            email=email,
            password=password,
            role=models.UserRole.ADMIN
        )
        
        user = crud.create_user(db=db, user=user_data)
        
        print()
        print("✅ Admin user created successfully!")
        print(f"   Name: {user.name}")
        print(f"   Email: {user.email}")
        print(f"   Role: {user.role.value}")
        print()
        print("You can now login with these credentials.")
        
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled")
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    create_admin_user()
