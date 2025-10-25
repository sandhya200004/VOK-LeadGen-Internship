from app.database import SessionLocal
from app.models import User

db = SessionLocal()
users = db.query(User).all()

print(f'\n📊 Total users in database: {len(users)}\n')
for u in users:
    print(f'✅ Email: {u.email}')
    print(f'   Name: {u.name}')
    print(f'   Role: {u.role}')
    print(f'   Active: {u.is_active}')
    print()

db.close()
