import os, getpass
from app.database import Base, engine, SessionLocal
from app.models import User
import bcrypt

Base.metadata.create_all(bind=engine)
username=os.getenv('CAMPUS_TRACE_ADMIN_USERNAME') or input('Admin username: ').strip()
password=os.getenv('CAMPUS_TRACE_ADMIN_PASSWORD') or getpass.getpass('Admin password: ')
if not username or not password:
    raise SystemExit('Username and password are required.')
if len(password) < 8:
    raise SystemExit('Password must contain at least 8 characters.')
db=SessionLocal()
try:
    existing=db.query(User).filter_by(username=username).first()
    if existing:
        if existing.role!='admin': raise SystemExit('That username belongs to a non-admin account.')
        existing.password_hash=bcrypt.hashpw(password.encode(),bcrypt.gensalt()).decode()
        existing.is_active=True
        db.commit();print(f'Updated admin password: {username}')
    else:
        db.add(User(username=username,full_name='Campus Trace Administrator',password_hash=bcrypt.hashpw(password.encode(),bcrypt.gensalt()).decode(),role='admin'))
        db.commit();print(f'Created admin user: {username}')
finally: db.close()
