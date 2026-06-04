
import os
import uuid
import shutil
from difflib import SequenceMatcher
from typing import Optional

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, Request, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from database import Base, engine, SessionLocal
from models import Complaint
from schemas import ComplaintCreate, StatusUpdate, ChatbotRequest
from ai_bridge import analyze_complaint
from chatbot_service import ask_municipality_chatbot


Base.metadata.create_all(bind=engine)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(
    title="CivicMind AI Belediye API",
    description="Belediyeler için yapay zekâ destekli vatandaş talep yönetim sistemi API dokümantasyonu.",
    version="2.0.0"
)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def clamp_risk_score(value):
    try:
        value = int(value)
    except Exception:
        value = 1
    return max(1, min(value, 10))


def complaint_to_dict(c: Complaint):
    return {
        "id": c.id,
        "title": c.title,
        "description": c.description,
        "location": c.location,
        "category": c.category,
        "department": c.department,
        "priority": c.priority,
        "risk_score": c.risk_score,
        "estimated_solution_time": c.estimated_solution_time,
        "ai_summary": c.ai_summary,
        "recommended_action": c.recommended_action,
        "image_url": c.image_url,
        "assigned_team": c.assigned_team,
        "estimated_cost": c.estimated_cost,
        "spam_score": c.spam_score,
        "trust_score": c.trust_score,
        "is_possible_spam": bool(c.is_possible_spam),
        "reporter_ip": c.reporter_ip,
        "status": c.status,
        "created_at": c.created_at.isoformat() if c.created_at else None
    }


def save_uploaded_image(image: Optional[UploadFile]):
    if image is None:
        return None

    allowed_extensions = [".jpg", ".jpeg", ".png", ".webp"]
    original_filename = image.filename or ""
    file_extension = os.path.splitext(original_filename)[1].lower()

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz dosya türü. Sadece jpg, jpeg, png veya webp yüklenebilir."
        )

    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    return f"/uploads/{unique_filename}"


def calculate_text_similarity(text1: str, text2: str):
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()


def analyze_spam_risk(db: Session, text: str, location: str, reporter_ip: Optional[str]):
    complaints = db.query(Complaint).all()

    spam_score = 1
    reasons = []

    if len(text.strip()) < 15:
        spam_score += 3
        reasons.append("Metin çok kısa")

    meaningless_words = ["asdf", "qwerty", "test", "deneme", "aaaa", "bbbb", "123123", "fake"]
    if any(word in text.lower() for word in meaningless_words):
        spam_score += 3
        reasons.append("Anlamsız/test içerik şüphesi")

    similar_count = 0
    same_location_count = 0
    same_ip_count = 0

    for complaint in complaints:
        similarity = calculate_text_similarity(text, complaint.description or "")

        if similarity >= 0.82:
            similar_count += 1

        if complaint.location == location:
            same_location_count += 1

        if reporter_ip and complaint.reporter_ip == reporter_ip:
            same_ip_count += 1

    if similar_count >= 2:
        spam_score += 3
        reasons.append("Benzer metinli tekrar eden şikayetler var")

    if same_location_count >= 5:
        spam_score += 1
        reasons.append("Aynı konumdan yoğun bildirim var")

    if same_ip_count >= 5:
        spam_score += 3
        reasons.append("Aynı IP adresinden çok sayıda bildirim var")

    spam_score = max(1, min(spam_score, 10))
    trust_score = max(1, 10 - spam_score + 1)

    return {
        "spam_score": spam_score,
        "trust_score": trust_score,
        "is_possible_spam": 1 if spam_score >= 7 else 0,
        "spam_reasons": reasons
    }


def create_complaint_record(
    db: Session,
    text: str,
    ai_result: dict,
    reporter_ip: Optional[str],
    image_url: Optional[str] = None
):
    risk_score = clamp_risk_score(ai_result.get("risk_score", 1))

    spam_result = analyze_spam_risk(
        db=db,
        text=text,
        location=ai_result.get("location", "Belirtilmedi"),
        reporter_ip=reporter_ip
    )

    complaint = Complaint(
        title=ai_result.get("title", "Başlık oluşturulamadı"),
        description=text,
        location=ai_result.get("location", "Belirtilmedi"),

        category=ai_result["category"],
        department=ai_result["department"],
        priority=ai_result["priority"],
        risk_score=risk_score,
        estimated_solution_time=ai_result["estimated_solution_time"],

        ai_summary=ai_result["ai_summary"],
        recommended_action=ai_result["recommended_action"],

        image_url=image_url,

        assigned_team=ai_result.get("assigned_team", ai_result["department"]),
        estimated_cost=ai_result.get("estimated_cost", "Maliyet saha incelemesi sonrası belirlenmeli"),

        spam_score=spam_result["spam_score"],
        trust_score=spam_result["trust_score"],
        is_possible_spam=spam_result["is_possible_spam"],
        reporter_ip=reporter_ip
    )

    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


def build_summary(complaints):
    return {
        "total_complaints": len(complaints),
        "pending_complaints": len([c for c in complaints if c.status == "pending"]),
        "in_progress_complaints": len([c for c in complaints if c.status == "in_progress"]),
        "resolved_complaints": len([c for c in complaints if c.status == "resolved"]),
        "rejected_complaints": len([c for c in complaints if c.status == "rejected"]),
        "critical_complaints": len([c for c in complaints if c.priority == "critical"]),
        "high_priority_complaints": len([c for c in complaints if c.priority == "high"]),
        "possible_spam_complaints": len([c for c in complaints if c.is_possible_spam == 1]),
        "with_image_complaints": len([c for c in complaints if c.image_url])
    }


def count_by_field(complaints, field_name: str, fallback="Bilinmeyen"):
    result = {}
    for complaint in complaints:
        value = getattr(complaint, field_name) or fallback
        result[value] = result.get(value, 0) + 1
    return result


def get_priority_distribution(complaints):
    result = {"low": 0, "medium": 0, "high": 0, "critical": 0}
    for complaint in complaints:
        priority = complaint.priority or "low"
        result[priority if priority in result else "low"] += 1
    return result


def get_status_distribution(complaints):
    result = {"pending": 0, "in_progress": 0, "resolved": 0, "rejected": 0}
    for complaint in complaints:
        status = complaint.status or "pending"
        result[status if status in result else "pending"] += 1
    return result


def get_heatmap_data(complaints):
    heatmap = {}

    for complaint in complaints:
        location = complaint.location or "Belirtilmedi"

        if location not in heatmap:
            heatmap[location] = {
                "location": location,
                "complaint_count": 0,
                "total_risk_score": 0,
                "average_risk_score": 0,
                "categories": {}
            }

        heatmap[location]["complaint_count"] += 1
        heatmap[location]["total_risk_score"] += complaint.risk_score or 1

        category = complaint.category or "Genel Talep"
        heatmap[location]["categories"][category] = heatmap[location]["categories"].get(category, 0) + 1

    result = []
    for location, data in heatmap.items():
        count = data["complaint_count"]
        data["average_risk_score"] = round(data["total_risk_score"] / count, 2)
        dominant_category = max(data["categories"], key=data["categories"].get)

        result.append({
            "location": location,
            "complaint_count": count,
            "average_risk_score": data["average_risk_score"],
            "dominant_category": dominant_category,
            "categories": data["categories"]
        })

    result.sort(key=lambda x: x["complaint_count"], reverse=True)
    return result


def get_repeated_problems(complaints):
    problem_map = {}

    for complaint in complaints:
        location = complaint.location or "Belirtilmedi"
        category = complaint.category or "Genel Talep"
        key = f"{location}__{category}"

        if key not in problem_map:
            problem_map[key] = {
                "location": location,
                "category": category,
                "complaint_count": 0,
                "average_risk_score": 0,
                "total_risk_score": 0
            }

        problem_map[key]["complaint_count"] += 1
        problem_map[key]["total_risk_score"] += complaint.risk_score or 1

    result = []
    for item in problem_map.values():
        if item["complaint_count"] >= 2:
            item["average_risk_score"] = round(item["total_risk_score"] / item["complaint_count"], 2)
            result.append({
                "location": item["location"],
                "category": item["category"],
                "complaint_count": item["complaint_count"],
                "average_risk_score": item["average_risk_score"],
                "insight": f"{item['location']} bölgesinde {item['category']} kategorisinde tekrar eden şikayetler tespit edildi."
            })

    result.sort(key=lambda x: x["complaint_count"], reverse=True)
    return result


def get_hourly_density(complaints):
    result = {str(hour).zfill(2) + ":00": 0 for hour in range(24)}
    for complaint in complaints:
        hour = complaint.created_at.hour
        key = str(hour).zfill(2) + ":00"
        result[key] += 1
    return result


def get_decision_panel_items(complaints, limit: Optional[int] = None):
    active = [c for c in complaints if c.status != "resolved"]
    active.sort(key=lambda c: (-(c.risk_score or 1), c.created_at))

    result = []
    for index, complaint in enumerate(active, start=1):
        result.append({
            "priority_order": index,
            "id": complaint.id,
            "title": complaint.title,
            "location": complaint.location,
            "category": complaint.category,
            "department": complaint.department,
            "assigned_team": complaint.assigned_team or complaint.department,
            "estimated_cost": complaint.estimated_cost or "Maliyet saha incelemesi sonrası belirlenmeli",
            "estimated_solution_time": complaint.estimated_solution_time,
            "risk_score": complaint.risk_score,
            "priority": complaint.priority,
            "status": complaint.status,
            "trust_score": complaint.trust_score,
            "spam_score": complaint.spam_score,
            "is_possible_spam": bool(complaint.is_possible_spam),
            "recommended_action": complaint.recommended_action,
            "image_url": complaint.image_url
        })

    return result[:limit] if limit else result


@app.get("/", summary="API Durum Kontrolü")
def home():
    return {"message": "CivicMind AI Belediye Talep Yönetim Sistemi çalışıyor"}


@app.post("/complaints", summary="Tek Metinden Akıllı Şikayet Oluştur")
def create_complaint(data: ComplaintCreate, request: Request, db: Session = Depends(get_db)):
    ai_result = analyze_complaint(data.text)
    reporter_ip = request.client.host if request.client else None

    complaint = create_complaint_record(
        db=db,
        text=data.text,
        ai_result=ai_result,
        reporter_ip=reporter_ip,
        image_url=None
    )

    return {
        "message": "Şikayet yapay zekâ ile analiz edilerek başarıyla oluşturuldu",
        "complaint": complaint_to_dict(complaint)
    }


@app.post("/complaints/with-image", summary="Fotoğraflı Akıllı Şikayet Oluştur")
def create_complaint_with_image(
    request: Request,
    text: str = Form(...),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    ai_result = analyze_complaint(text)
    reporter_ip = request.client.host if request.client else None
    image_url = save_uploaded_image(image)

    complaint = create_complaint_record(
        db=db,
        text=text,
        ai_result=ai_result,
        reporter_ip=reporter_ip,
        image_url=image_url
    )

    return {
        "message": "Fotoğraflı şikayet yapay zekâ ile analiz edilerek başarıyla oluşturuldu",
        "complaint": complaint_to_dict(complaint)
    }


@app.post("/chatbot", summary="Belediye Bilgi Asistanı")
def municipality_chatbot(data: ChatbotRequest):
    result = ask_municipality_chatbot(data.question)
    return {"message": "Chatbot cevabı başarıyla oluşturuldu", "response": result}


@app.get("/complaints", summary="Şikayetleri Filtreli Listele")
def get_complaints(
    order: str = Query("desc", pattern="^(asc|desc)$"),
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    location: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db)
):
    query = db.query(Complaint)

    if status:
        query = query.filter(Complaint.status == status)

    if priority:
        query = query.filter(Complaint.priority == priority)

    if category:
        query = query.filter(Complaint.category.ilike(f"%{category}%"))

    if location:
        query = query.filter(Complaint.location.ilike(f"%{location}%"))

    if search:
        like = f"%{search}%"
        query = query.filter(
            (Complaint.title.ilike(like)) |
            (Complaint.description.ilike(like)) |
            (Complaint.location.ilike(like)) |
            (Complaint.category.ilike(like))
        )

    query = query.order_by(Complaint.created_at.asc() if order == "asc" else Complaint.created_at.desc())

    complaints = query.limit(limit).all()
    return [complaint_to_dict(c) for c in complaints]


@app.get("/complaints/{complaint_id}", summary="Tek Şikayet Getir")
def get_complaint_by_id(complaint_id: int, db: Session = Depends(get_db)):
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()

    if not complaint:
        raise HTTPException(status_code=404, detail="Şikayet bulunamadı")

    return complaint_to_dict(complaint)


@app.put("/complaints/{complaint_id}/status", summary="Şikayet Durumunu Güncelle")
def update_complaint_status(complaint_id: int, data: StatusUpdate, db: Session = Depends(get_db)):
    allowed_statuses = ["pending", "in_progress", "resolved", "rejected"]

    if data.status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Geçersiz durum. Kullanılabilir durumlar: pending, in_progress, resolved, rejected"
        )

    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()

    if not complaint:
        raise HTTPException(status_code=404, detail="Şikayet bulunamadı")

    complaint.status = data.status
    db.commit()
    db.refresh(complaint)

    return {
        "message": "Şikayet durumu başarıyla güncellendi",
        "complaint": complaint_to_dict(complaint)
    }


@app.get("/dashboard/overview", summary="Frontend İçin Tek Parça Dashboard Özeti")
def dashboard_overview(db: Session = Depends(get_db)):
    complaints = db.query(Complaint).all()
    heatmap = get_heatmap_data(complaints)

    top_location = (
        {
            "location": heatmap[0]["location"],
            "complaint_count": heatmap[0]["complaint_count"],
            "average_risk_score": heatmap[0]["average_risk_score"],
            "dominant_category": heatmap[0]["dominant_category"]
        }
        if heatmap
        else {"location": None, "complaint_count": 0, "message": "Henüz şikayet kaydı bulunmuyor"}
    )

    return {
        "summary": build_summary(complaints),
        "by_status": get_status_distribution(complaints),
        "by_priority": get_priority_distribution(complaints),
        "by_category": count_by_field(complaints, "category", "Bilinmeyen"),
        "by_location": count_by_field(complaints, "location", "Bilinmeyen"),
        "top_location": top_location,
        "decision_panel": get_decision_panel_items(complaints, limit=5),
        "heatmap": heatmap[:10],
        "repeated_problems": get_repeated_problems(complaints)[:10],
        "hourly_density": get_hourly_density(complaints)
    }


@app.get("/dashboard/summary", summary="Dashboard Özet Bilgileri")
def dashboard_summary(db: Session = Depends(get_db)):
    return build_summary(db.query(Complaint).all())


@app.get("/dashboard/by-status", summary="Duruma Göre Dağılım")
def dashboard_by_status(db: Session = Depends(get_db)):
    return get_status_distribution(db.query(Complaint).all())


@app.get("/dashboard/by-category", summary="Kategoriye Göre Dağılım")
def dashboard_by_category(db: Session = Depends(get_db)):
    return count_by_field(db.query(Complaint).all(), "category", "Bilinmeyen")


@app.get("/dashboard/by-location", summary="Konuma Göre Dağılım")
def dashboard_by_location(db: Session = Depends(get_db)):
    return count_by_field(db.query(Complaint).all(), "location", "Bilinmeyen")


@app.get("/dashboard/by-priority", summary="Önceliğe Göre Dağılım")
def dashboard_by_priority(db: Session = Depends(get_db)):
    return get_priority_distribution(db.query(Complaint).all())


@app.get("/dashboard/critical-complaints", summary="Kritik Şikayetler")
def dashboard_critical_complaints(db: Session = Depends(get_db)):
    complaints = (
        db.query(Complaint)
        .filter(Complaint.priority == "critical")
        .order_by(Complaint.created_at.desc())
        .all()
    )
    return [complaint_to_dict(c) for c in complaints]


@app.get("/dashboard/spam-complaints", summary="Şüpheli Şikayetler")
def dashboard_spam_complaints(db: Session = Depends(get_db)):
    complaints = (
        db.query(Complaint)
        .filter(Complaint.is_possible_spam == 1)
        .order_by(Complaint.spam_score.desc(), Complaint.created_at.desc())
        .all()
    )
    return [complaint_to_dict(c) for c in complaints]


@app.get("/dashboard/by-date", summary="Tarihe Göre Sıralama")
def dashboard_by_date(order: str = "desc", db: Session = Depends(get_db)):
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Geçersiz sıralama. Kullanılabilir değerler: asc, desc")

    query = db.query(Complaint)
    complaints = query.order_by(Complaint.created_at.asc() if order == "asc" else Complaint.created_at.desc()).all()
    return [complaint_to_dict(c) for c in complaints]


@app.get("/dashboard/top-location", summary="En Çok Şikayet Gelen Bölge")
def dashboard_top_location(db: Session = Depends(get_db)):
    heatmap = get_heatmap_data(db.query(Complaint).all())

    if not heatmap:
        return {"location": None, "complaint_count": 0, "message": "Henüz şikayet kaydı bulunmuyor"}

    return {
        "location": heatmap[0]["location"],
        "complaint_count": heatmap[0]["complaint_count"],
        "average_risk_score": heatmap[0]["average_risk_score"],
        "dominant_category": heatmap[0]["dominant_category"]
    }


@app.get("/dashboard/decision-panel", summary="Belediye Karar Destek Paneli")
def dashboard_decision_panel(db: Session = Depends(get_db)):
    return get_decision_panel_items(db.query(Complaint).all())


@app.get("/dashboard/heatmap", summary="Şikayet Yoğunluk Haritası Verisi")
def dashboard_heatmap(db: Session = Depends(get_db)):
    return get_heatmap_data(db.query(Complaint).all())


@app.get("/dashboard/repeated-problems", summary="Tekrar Eden Problemler")
def dashboard_repeated_problems(db: Session = Depends(get_db)):
    return get_repeated_problems(db.query(Complaint).all())


@app.get("/dashboard/hourly-density", summary="Saat Bazlı Şikayet Yoğunluğu")
def dashboard_hourly_density(db: Session = Depends(get_db)):
    return get_hourly_density(db.query(Complaint).all())
