"""
Reset Admin Password Script
Updates the password for the admin user
"""
from app.database import SessionLocal
from app.models import User, UserRole
from app.auth import get_password_hash

def reset_admin_password():
    db = SessionLocal()
    try:
        # Find admin user
        admin = db.query(User).filter(
            User.email == "veerajmatnale@gmail.com"
        ).first()
        
        if not admin:
            print("❌ Admin user not found!")
            return
        
        # New password
        new_password = "admin123"  # Change this if you want a different password
        
        # Hash and update password
        admin.password = get_password_hash(new_password)
        db.commit()
        
        print("✅ Password reset successful!")
        print(f"\n📧 Email: {admin.email}")
        print(f"👤 Name: {admin.name}")
        print(f"🔑 New Password: {new_password}")
        print(f"👑 Role: {admin.role.value}")
        print("\n⚠️  Please save this password and change it after logging in!")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_admin_password()
