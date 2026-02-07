#!/usr/bin/env python3
"""Script to delete a specific user or all users from the database"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import models
import sys

# Connect to database
engine = create_engine("sqlite:///./app.db", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

db = SessionLocal()
try:
    # Show current users
    users = db.query(models.User).all()
    print(f"\n=== Current Users ({len(users)}) ===")
    for user in users:
        print(f"  ID: {user.id}, Username: {user.username}, Email: {user.email}")
    
    # Ask for confirmation
    print("\n[WARNING] This will DELETE ALL users from the database!")
    response = input("Type 'YES' to confirm deletion: ")
    
    if response == "YES":
        # Delete all users
        count = db.query(models.User).delete()
        db.commit()
        print(f"\n[SUCCESS] Deleted {count} users successfully!")
    else:
        print("\n[CANCELLED] Deletion cancelled")
        
except Exception as e:
    print(f"\n[ERROR] {str(e)}")
    db.rollback()
finally:
    db.close()
