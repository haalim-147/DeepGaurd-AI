from fastapi import FastAPI
from fastapi import Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel

from backend.database import get_db
from backend import models
from backend.auth import verify_password, hash_password

from services.image_detector import analyze_image


class LoginRequest(BaseModel):
    email: str
    password: str


class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

app = FastAPI(title="DeepGaurd")

# --- CORS SETUP ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "DeepGaurd AI Backend is running"}


# ===== AUTHENTICATION =====

@app.post("/auth/login")
def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(
        models.User.email == credentials.email
    ).first()

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if user.status != "active":
        raise HTTPException(status_code=403, detail="Account is not active")

    return {
        "message": "Login successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role
        }
    }


@app.post("/auth/signup")
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    existing_user = db.query(models.User).filter(
        models.User.email == data.email
    ).first()

    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = models.User(
        name=data.name,
        email=data.email,
        password_hash=hash_password(data.password),
        role="user",
        status="active"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "Signup successful",
        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email,
            "role": new_user.role
        }
    }

from fastapi import UploadFile, File

@app.post("/uploadfile/")
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    image_info = analyze_image(file_path)

    new_analysis = models.Analysis(
        user_id=None,  
        file_name=file.filename,
        file_type="image",
        result=image_info["result"],
        confidence=image_info["confidence"]
    )
    db.add(new_analysis)
    db.commit()
    db.refresh(new_analysis)

    return {
        "filename": file.filename,
        "message": "File uploaded successfully",
        "path": file_path,
        "image_info": image_info,
        "analysis_id": new_analysis.id
    }

@app.get("/admin/dashboard/stats")
def dashboard_stats(db: Session = Depends(get_db)):

    total_users = db.query(models.User).count()
    total_analyses = db.query(models.Analysis).count()

    real_count = db.query(models.Analysis).filter(
        models.Analysis.result == "Real"
    ).count()

    fake_count = db.query(models.Analysis).filter(
        models.Analysis.result == "Fake"
    ).count()

    return {
        "total_users": total_users,
        "total_analyses": total_analyses,
        "real_count": real_count,
        "fake_count": fake_count
    }

@app.get("/admin/dashboard/recent-analyses")
def recent_analyses(db: Session = Depends(get_db)):

    analyses = db.query(models.Analysis).order_by(
        models.Analysis.created_at.desc()
    ).limit(10).all()

    return [
        {
            "id": analysis.id,
            "file_name": analysis.file_name,
            "file_type": analysis.file_type,
            "result": analysis.result,
            "confidence": analysis.confidence,
            "created_at": analysis.created_at
        }
        for analysis in analyses
    ]

@app.get("/admin/dashboard/recent-users")
def recent_users(db: Session = Depends(get_db)):

    users = db.query(models.User).order_by(
        models.User.created_at.desc()
    ).limit(10).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "status": user.status,
            "created_at": user.created_at
        }
        for user in users
    ]

@app.get("/admin/dashboard/file-types")
def file_type_distribution(db: Session = Depends(get_db)):

    image_count = db.query(models.Analysis).filter(
        models.Analysis.file_type == "image"
    ).count()

    video_count = db.query(models.Analysis).filter(
        models.Analysis.file_type == "video"
    ).count()

    audio_count = db.query(models.Analysis).filter(
        models.Analysis.file_type == "audio"
    ).count()

    return {
        "image": image_count,
        "video": video_count,
        "audio": audio_count
    }

# ===== FULL LISTS FOR OTHER ADMIN PAGES =====

@app.get("/admin/users")
def get_all_users(db: Session = Depends(get_db)):
    users = db.query(models.User).order_by(
        models.User.created_at.desc()
    ).all()

    return [
        {
            "id": u.id,
            "name": u.name,
            "email": u.email,
            "role": u.role,
            "status": u.status,
            "created_at": u.created_at
        }
        for u in users
    ]

@app.get("/admin/analyses")
def get_all_analyses(db: Session = Depends(get_db)):
    results = (
        db.query(models.Analysis, models.User.name)
        .outerjoin(models.User, models.Analysis.user_id == models.User.id)
        .order_by(models.Analysis.created_at.desc())
        .all()
    )

    return [
        {
            "id": analysis.id,
            "user_name": user_name or "Unknown",
            "file_name": analysis.file_name,
            "file_type": analysis.file_type,
            "result": analysis.result,
            "confidence": analysis.confidence,
            "created_at": analysis.created_at
        }
        for analysis, user_name in results
    ]

@app.get("/admin/feedback")
def get_all_feedback(db: Session = Depends(get_db)):
    results = (
        db.query(models.Feedback, models.User.name)
        .outerjoin(models.User, models.Feedback.user_id == models.User.id)
        .order_by(models.Feedback.created_at.desc())
        .all()
    )

    return [
        {
            "id": fb.id,
            "user_name": user_name or "Unknown",
            "message": fb.message,
            "rating": fb.rating,
            "status": fb.status,
            "created_at": fb.created_at
        }
        for fb, user_name in results
    ]

@app.get("/admin/audit-logs")
def get_all_audit_logs(db: Session = Depends(get_db)):
    results = (
        db.query(models.AuditLog, models.User.name)
        .outerjoin(models.User, models.AuditLog.admin_id == models.User.id)
        .order_by(models.AuditLog.created_at.desc())
        .all()
    )

    return [
        {
            "id": log.id,
            "activity": log.activity,
            "admin_name": admin_name or "System",
            "description": log.description,
            "ip_address": log.ip_address,
            "created_at": log.created_at
        }
        for log, admin_name in results
    ]