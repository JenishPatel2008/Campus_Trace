import os, sys
from app.database import Base, engine, SessionLocal
from app.models import User
import bcrypt

Base.metadata.create_all(bind=engine)
username=os.getenv('CAMPUS_TRACE_ADMIN_USERNAME')
password=os.getenv('CAMPUS_TRACE_ADMIN_PASSWORD')
if not username or not password:
    raise SystemExit('Set CAMPUS_TRACE_ADMIN_USERNAME and CAMPUS_TRACE_ADMIN_PASSWORD first.')
db=SessionLocal()
try:
    if db.query(User).filter_by(username=username).first(): raise SystemExit('Admin username already exists.')
    db.add(User(username=username,full_name='Campus Trace Administrator',password_hash=bcrypt.hashpw(password.encode(),bcrypt.gensalt()).decode(),role='admin'))
    db.commit();print(f'Created admin user: {username}')
finally: db.close()
