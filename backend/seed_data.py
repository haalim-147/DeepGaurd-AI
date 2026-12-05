"""
Dummy data insert karne ke liye script.
Isko backend folder ke andar rakho (jahan database.py aur models.py hain)
aur project ke root se run karo:

    python -m backend.seed_data

Yeh sirf TESTING ke liye hai - real users real signup se aayenge,
asal password hashing abhi nahi ki gayi (woh baad mein auth system
banate waqt karenge, abhi sirf dummy string daal rahe hain).
"""

from backend.database import SessionLocal
from backend import models
from backend.auth import hash_password

db = SessionLocal()

# Test ke liye yeh password sab dummy users ka common password hai
TEST_PASSWORD = "password123"

try:
    # ---- 3 dummy users ----
    dummy_users = [
        models.User(
            name="Ali Raza",
            email="ali.raza@example.com",
            password_hash=hash_password(TEST_PASSWORD),
            role="user",
            status="active",
        ),
        models.User(
            name="Sara Khan",
            email="sara.khan@example.com",
            password_hash=hash_password(TEST_PASSWORD),
            role="user",
            status="active",
        ),
        models.User(
            name="Admin User",
            email="admin@deepguard.com",
            password_hash=hash_password(TEST_PASSWORD),
            role="admin",
            status="active",
        ),
    ]
    db.add_all(dummy_users)
    db.commit()

    # refresh to get their ids
    for u in dummy_users:
        db.refresh(u)

    # ---- 4 dummy analyses (mix of image/video/audio, real/fake) ----
    dummy_analyses = [
        models.Analysis(
            user_id=dummy_users[0].id,
            file_name="selfie_test.jpg",
            file_type="image",
            result="Real",
            confidence=0.92,
        ),
        models.Analysis(
            user_id=dummy_users[0].id,
            file_name="suspicious_clip.mp4",
            file_type="video",
            result="Fake",
            confidence=0.87,
        ),
        models.Analysis(
            user_id=dummy_users[1].id,
            file_name="voice_note.mp3",
            file_type="audio",
            result="Real",
            confidence=0.78,
        ),
        models.Analysis(
            user_id=dummy_users[1].id,
            file_name="deepfake_sample.png",
            file_type="image",
            result="Fake",
            confidence=0.95,
        ),
    ]
    db.add_all(dummy_analyses)

    # ---- 2 dummy feedback entries ----
    dummy_feedback = [
        models.Feedback(
            user_id=dummy_users[0].id,
            message="App kaafi accurate lag raha hai, acha kaam hai.",
            rating=5,
            status="pending",
        ),
        models.Feedback(
            user_id=dummy_users[1].id,
            message="Video upload thoda slow hai mere liye.",
            rating=3,
            status="pending",
        ),
    ]
    db.add_all(dummy_feedback)

    # ---- 2 dummy audit logs ----
    dummy_logs = [
        models.AuditLog(
            admin_id=dummy_users[2].id,
            activity="Login",
            description="Admin logged into dashboard",
            ip_address="127.0.0.1",
        ),
        models.AuditLog(
            admin_id=dummy_users[2].id,
            activity="User Status Change",
            description="Marked Ali Raza as active",
            ip_address="127.0.0.1",
        ),
    ]
    db.add_all(dummy_logs)

    db.commit()
    print("Dummy data insert ho gaya! 3 users, 4 analyses, 2 feedback, 2 audit logs.")

except Exception as e:
    db.rollback()
    print("Kuch ghalat ho gaya, data insert nahi hua:")
    print(e)

finally:
    db.close()