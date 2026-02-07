#!/usr/bin/env python3
"""Quick script to check what users are in the database"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import models

# Connect to database
engine = create_engine("sqlite:///./app.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

db = SessionLocal()
try:
    users = db.query(models.User).all()
    print(f"\n=== Current Users in Database ({len(users)}) ===")
    for user in users:
        print(f"  ID: {user.id}, Username: {user.username}, Email: {user.email}")
    
    if not users:
        print("  No users found in database")
finally:
    db.close()
