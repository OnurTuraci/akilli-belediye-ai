import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class BelediyeAnalizModeli(BaseModel):
    baslik: str = Field(
        description=(
            "Şikayet için kısa ve net başlık. "
            "En fazla 8 kelime olmalı. "
            "Örn: Okul önünde yol çukuru, Çöp konteynerleri dolu, Parkta kırık salıncak"
        )
    )

    konum: str = Field(
        description=(
            "Şikayet metninden çıkarılan mahalle, sokak, cadde veya bölge bilgisi. "
            "Konum belirtilmemişse 'Belirtilmedi' yaz."
        )
    )

    kategori: str = Field(
        description=(
            "Şikayetin ana kategorisi. Sadece şu kategorilerden en uygun olanı seç: "
            "Yol ve Altyapı, Temizlik ve Çevre, Park ve Bahçeler, Sokak Hayvanları, "
            "Ulaşım ve Trafik, Aydınlatma, Zabıta, Sosyal Yardım, İmar ve Şehircilik, "
            "Acil Durum, Genel Talep"
        )
    )

    departman: str = Field(
        description=(
            "Şikayetin yönlendirileceği belediye müdürlüğü. "
            "Örnekler: Fen İşleri Müdürlüğü, Temizlik İşleri Müdürlüğü, "
            "Park ve Bahçeler Müdürlüğü, Veteriner İşleri Müdürlüğü, "
            "Ulaşım Hizmetleri Müdürlüğü, Zabıta Müdürlüğü, "
            "İtfaiye Müdürlüğü, İmar ve Şehircilik Müdürlüğü, "
            "Sosyal Yardım İşleri Müdürlüğü, Beyaz Masa"
        )
    )

    aciliyet_skoru: int = Field(
        description="1 ile 10 arasında risk/aciliyet skoru. 10 en kritik durumdur."
    )

    oncelik: str = Field(
        description="Öncelik seviyesi. Sadece şu değerlerden biri olmalı: low, medium, high, critical"
    )

    tahmini_cozum_suresi: str = Field(
        description=(
            "Tahmini çözüm süresi. Mutlaka saat veya gün cinsinden yazılmalı. "
            "Örnekler: 0-2 saat, 2-6 saat, 12-24 saat, 24-48 saat, 2-5 gün."
        )
    )

    ozet_metin: str = Field(
        description="Şikayetin belediye personelinin hızlıca anlayacağı 1 cümlelik resmi Türkçe özeti."
    )

    mudahale_onerisi: str = Field(
        description="Belediye ekipleri için kısa ve uygulanabilir ilk müdahale önerisi."
    )

    ekip_onerisi: str = Field(
        description=(
            "Bu şikayet için yönlendirilmesi gereken saha ekibi. "
            "Örn: Fen İşleri bakım ekibi, Temizlik saha ekibi, İtfaiye acil müdahale ekibi"
        )
    )

    tahmini_maliyet: str = Field(
        description=(
            "Belediye için yaklaşık müdahale maliyeti. TL cinsinden aralık ver. "
            "Örn: 500-1500 TL, 2000-5000 TL. Emin değilsen "
            "'Maliyet saha incelemesi sonrası belirlenmeli' yaz."
        )
    )


ALLOWED_CATEGORIES = [
    "Yol ve Altyapı",
    "Temizlik ve Çevre",
    "Park ve Bahçeler",
    "Sokak Hayvanları",
    "Ulaşım ve Trafik",
    "Aydınlatma",
    "Zabıta",
    "Sosyal Yardım",
    "İmar ve Şehircilik",
    "Acil Durum",
    "Genel Talep"
]

ALLOWED_PRIORITIES = ["low", "medium", "high", "critical"]


def clamp_risk_score(score):
    try:
        score = int(score)
    except Exception:
        score = 1

    return max(1, min(score, 10))


def normalize_priority(priority: str, risk_score: int):
    if priority:
        p = priority.lower().strip()

        if p in ALLOWED_PRIORITIES:
            return p

    if risk_score >= 9:
        return "critical"
    elif risk_score >= 7:
        return "high"
    elif risk_score >= 4:
        return "medium"
    else:
        return "low"


def normalize_solution_time(solution_time: str, priority: str):
    if solution_time:
        s = solution_time.strip().lower()

        if "saat" in s or "gün" in s:
            return solution_time.strip()

    if priority == "critical":
        return "0-2 saat"
    elif priority == "high":
        return "12-24 saat"
    elif priority == "medium":
        return "24-48 saat"
    else:
        return "2-5 gün"


def normalize_category(category: str):
    if not category:
        return "Genel Talep"

    c = category.strip()

    for allowed in ALLOWED_CATEGORIES:
        if c.lower() == allowed.lower():
            return allowed

    c_lower = c.lower()

    if "yol" in c_lower or "altyapı" in c_lower or "kaldırım" in c_lower:
        return "Yol ve Altyapı"

    if "çöp" in c_lower or "temizlik" in c_lower or "atık" in c_lower or "çevre" in c_lower:
        return "Temizlik ve Çevre"

    if "park" in c_lower or "bahçe" in c_lower:
        return "Park ve Bahçeler"

    if "hayvan" in c_lower or "veteriner" in c_lower:
        return "Sokak Hayvanları"

    if "trafik" in c_lower or "ulaşım" in c_lower:
        return "Ulaşım ve Trafik"

    if "ışık" in c_lower or "aydınlatma" in c_lower or "lamba" in c_lower:
        return "Aydınlatma"

    if "yangın" in c_lower or "duman" in c_lower or "acil" in c_lower:
        return "Acil Durum"

    return "Genel Talep"


def normalize_department(department: str, category: str):
    if not department:
        department = ""

    dep = department.lower()
    cat = category.lower()

    if "itfaiye" in dep or "yangın" in cat or "acil" in cat:
        return "İtfaiye Müdürlüğü"

    if "fen" in dep or "yol" in cat or "altyapı" in cat or "aydınlatma" in cat:
        return "Fen İşleri Müdürlüğü"

    if "temizlik" in dep or "çevre" in cat or "atık" in cat:
        return "Temizlik İşleri Müdürlüğü"

    if "park" in dep or "bahçe" in dep or "park" in cat:
        return "Park ve Bahçeler Müdürlüğü"

    if "veteriner" in dep or "hayvan" in cat:
        return "Veteriner İşleri Müdürlüğü"

    if "ulaşım" in dep or "trafik" in cat:
        return "Ulaşım Hizmetleri Müdürlüğü"

    if "zabıta" in dep or "zabıta" in cat:
        return "Zabıta Müdürlüğü"

    if "imar" in dep or "imar" in cat:
        return "İmar ve Şehircilik Müdürlüğü"

    if "sosyal" in dep or "yardım" in cat:
        return "Sosyal Yardım İşleri Müdürlüğü"

    return "Beyaz Masa"


def fallback_analysis(description: str):
    return {
        "title": "Genel Talep",
        "location": "Belirtilmedi",
        "category": "Genel Talep",
        "department": "Beyaz Masa",
        "priority": "low",
        "risk_score": 1,
        "estimated_solution_time": "2-5 gün",
        "ai_summary": "Şikayet yapay zekâ tarafından analiz edilemediği için genel talep olarak kaydedildi.",
        "recommended_action": "Talep belediye personeli tarafından manuel olarak incelenmeli ve ilgili birime yönlendirilmelidir.",
        "assigned_team": "Beyaz Masa değerlendirme ekibi",
        "estimated_cost": "Maliyet saha incelemesi sonrası belirlenmeli"
    }


def real_ai_analysis(description: str):
    if not GEMINI_API_KEY:
        raise Exception("GEMINI_API_KEY .env içinde bulunamadı.")

    client = genai.Client(api_key=GEMINI_API_KEY)

    system_instruction = """
Sen belediyeler için çalışan profesyonel bir yapay zekâ karar destek asistanısın.

Görevin:
Vatandaşlardan gelen tek parça şikayet metnini analiz etmek,
bu metinden kısa başlık çıkarmak,
metinden konum bilgisini çıkarmak,
şikayeti doğru kategoriye ayırmak,
ilgili belediye müdürlüğüne yönlendirmek,
1 ile 10 arasında risk/aciliyet skoru vermek,
öncelik seviyesi belirlemek,
tahmini çözüm süresi üretmek,
kısa özet çıkarmak,
belediye ekipleri için uygulanabilir ilk müdahale önerisi üretmek,
hangi ekibin yönlendirilmesi gerektiğini belirtmek
ve yaklaşık maliyet tahmini yapmaktır.

Çıktı kalitesi kuralları:
- Bütün metinler Türkçe olmalı.
- Dil resmi, kısa, net ve belediye personeline uygun olmalı.
- Vatandaşla konuşur gibi değil, belediye iç karar destek sistemi gibi yaz.
- Özet metin tek cümle olmalı.
- Müdahale önerisi tek cümle olmalı.
- Belirsiz, genel ve yuvarlak ifadelerden kaçın.

Başlık ve konum kuralları:
- baslik en fazla 8 kelime olmalı.
- konum alanı mahalle, sokak, cadde veya bölge bilgisinden çıkarılmalı.
- Konum belirtilmemişse konum alanına "Belirtilmedi" yaz.

Kategori kuralları:
- Kategori sadece şu listeden seçilmeli:
  Yol ve Altyapı,
  Temizlik ve Çevre,
  Park ve Bahçeler,
  Sokak Hayvanları,
  Ulaşım ve Trafik,
  Aydınlatma,
  Zabıta,
  Sosyal Yardım,
  İmar ve Şehircilik,
  Acil Durum,
  Genel Talep.

Risk skoru kuralları:
- aciliyet_skoru kesinlikle 1 ile 10 arasında olmalı.
- 1-3: düşük riskli rutin talepler.
- 4-6: orta riskli yaşam kalitesini etkileyen durumlar.
- 7-8: yüksek riskli güvenlik veya yoğun mağduriyet içeren durumlar.
- 9-10: kritik, can güvenliği veya acil müdahale gerektiren durumlar.
- Yangın, yoğun duman, patlama, yaralanma, elektrik tehlikesi gibi durumlar 9 veya 10 olmalı.
- Okul, çocuk, yaşlı, engelli, trafik, kalabalık alan gibi faktörler riski artırmalı.

Öncelik kuralları:
- oncelik sadece şu değerlerden biri olmalı: low, medium, high, critical.
- 1-3 risk skoru için low.
- 4-6 risk skoru için medium.
- 7-8 risk skoru için high.
- 9-10 risk skoru için critical.

Tahmini çözüm süresi kuralları:
- tahmini_cozum_suresi mutlaka saat veya gün cinsinden yazılmalı.
- Geçerli örnekler: 0-2 saat, 2-6 saat, 12-24 saat, 24-48 saat, 2-5 gün.
- Critical durumlarda genellikle 0-2 saat.
- High durumlarda genellikle 12-24 saat.
- Medium durumlarda genellikle 24-48 saat.
- Low durumlarda genellikle 2-5 gün.

Karar destek kuralları:
- ekip_onerisi alanında hangi belediye ekibinin yönlendirilmesi gerektiğini yaz.
- tahmini_maliyet alanında yaklaşık maliyet aralığı ver.
- Maliyet tahmini TL cinsinden olmalı.
- Emin olunamayan durumlarda "Maliyet saha incelemesi sonrası belirlenmeli" yaz.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Şikayet Metni: {description}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=BelediyeAnalizModeli,
            system_instruction=system_instruction,
            temperature=0.1
        ),
    )

    ai_model = BelediyeAnalizModeli.model_validate_json(response.text)

    risk_score = clamp_risk_score(ai_model.aciliyet_skoru)
    priority = normalize_priority(ai_model.oncelik, risk_score)
    category = normalize_category(ai_model.kategori)
    department = normalize_department(ai_model.departman, category)
    estimated_solution_time = normalize_solution_time(
        ai_model.tahmini_cozum_suresi,
        priority
    )

    return {
        "title": ai_model.baslik.strip() if ai_model.baslik else "Başlık oluşturulamadı",
        "location": ai_model.konum.strip() if ai_model.konum else "Belirtilmedi",
        "category": category,
        "department": department,
        "priority": priority,
        "risk_score": risk_score,
        "estimated_solution_time": estimated_solution_time,
        "ai_summary": ai_model.ozet_metin.strip(),
        "recommended_action": ai_model.mudahale_onerisi.strip(),
        "assigned_team": ai_model.ekip_onerisi.strip(),
        "estimated_cost": ai_model.tahmini_maliyet.strip()
    }


def analyze_complaint(description: str):
    try:
        return real_ai_analysis(description)

    except Exception as e:
        print("AI hatası, fallback kullanıldı:", e)
        return fallback_analysis(description)