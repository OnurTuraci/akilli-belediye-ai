import os
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=ENV_PATH)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


class ChatbotAIResponse(BaseModel):
    answer: str = Field(
        description="Kullanıcının sorusuna Türkçe, yardımcı, anlaşılır ve kısa cevap."
    )

    related_department: str = Field(
        description=(
            "Soruyla ilgili belediye birimi. "
            "Örnekler: Ulaşım Hizmetleri Müdürlüğü, Fen İşleri Müdürlüğü, "
            "Temizlik İşleri Müdürlüğü, Zabıta Müdürlüğü, İmar ve Şehircilik Müdürlüğü, "
            "Veteriner İşleri Müdürlüğü, Sosyal Yardım İşleri Müdürlüğü, Beyaz Masa. "
            "Bilinmiyorsa 'Bilinmiyor' yaz."
        )
    )

    confidence: int = Field(
        description="1 ile 10 arasında cevap güven skoru. Kesin bilgi yoksa düşük ver."
    )

    suggested_action: str = Field(
        description="Kullanıcıya önerilen sonraki adım."
    )


def detect_basic_intent(question: str):
    q = question.lower()

    complaint_keywords = [
        "şikayet", "bozuk", "kırık", "çukur", "yanmıyor", "çalışmıyor",
        "toplanmadı", "kesildi", "arıza", "tehlikeli", "duman", "yangın",
        "su yok", "çöp dolu", "köpek saldırıyor", "yaralı hayvan"
    ]

    if any(word in q for word in complaint_keywords):
        return "complaint_or_fault"

    info_keywords = [
        "nasıl", "nereden", "hangi", "ne zaman", "kaçta", "saat",
        "başvuru", "belge", "ücret", "otobüs", "imar", "ruhsat",
        "yardım", "çöp", "pazar", "nikah", "vergi"
    ]

    if any(word in q for word in info_keywords):
        return "municipal_information"

    return "general"


def fallback_chatbot_answer(question: str):
    intent = detect_basic_intent(question)

    if intent == "complaint_or_fault":
        return {
            "answer": (
                "Bu ifade bir şikayet veya arıza bildirimi gibi görünüyor. "
                "Olayın ne olduğunu ve konum bilgisini şikayet oluşturma alanına yazarsanız sistem ilgili birimi, risk skorunu ve tahmini çözüm süresini otomatik belirleyebilir."
            ),
            "related_department": "Beyaz Masa",
            "confidence": 5,
            "suggested_action": "Şikayet oluşturma formuna olayın konumunu ve kısa açıklamasını yazın."
        }

    return {
        "answer": (
            "Bu konuda şu anda net bir yanıt üretilemedi. Belediyenin ulaşım, imar, temizlik, sosyal yardım, yol bakım, parklar, zabıta ve sokak hayvanları gibi hizmetleri hakkında soru sorabilirsiniz."
        ),
        "related_department": "Bilinmiyor",
        "confidence": 3,
        "suggested_action": "Sorunuzu daha açık yazarak tekrar deneyin veya ilgili belediye birimine başvurun."
    }


def clamp_confidence(value):
    try:
        value = int(value)
    except Exception:
        value = 5

    return max(1, min(value, 10))


def ask_municipality_chatbot(question: str):
    if not GEMINI_API_KEY:
        return fallback_chatbot_answer(question)

    intent = detect_basic_intent(question)

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        system_instruction = """
Sen CivicMind AI içinde çalışan gelişmiş bir belediye vatandaş asistanısın.

Görevin:
Vatandaşların belediye hizmetleriyle ilgili sorularına yardımcı olmak,
genel belediye süreçlerini açıklamak,
hangi belediye biriminin ilgilenebileceğini söylemek,
şikayet veya arıza bildirimi gibi durumlarda kullanıcıyı şikayet oluşturma formuna yönlendirmek,
kesin olmayan konularda uydurma bilgi vermeden dikkatli yönlendirme yapmaktır.

Kapsam:
- Belediye otobüsleri ve ulaşım
- İmar, ruhsat ve yapı başvuruları
- Sosyal yardım başvuruları
- Çöp toplama ve temizlik hizmetleri
- Yol, kaldırım, asfalt, rögar ve altyapı sorunları
- Park ve bahçeler
- Sokak hayvanları
- Zabıta denetimleri
- Aydınlatma arızaları
- Belediye vergileri ve ödeme süreçleri
- Nikah, kültür, etkinlik ve belediye sosyal hizmetleri
- Afet, yangın ve acil belediye yönlendirmeleri

Cevap kuralları:
- Türkçe cevap ver.
- Vatandaşın anlayacağı sade bir dil kullan.
- Cevap kısa ama gerçekten yardımcı olsun.
- Gereksiz uzun açıklama yapma.
- Kesin saat, ücret, tarih, mevzuat maddesi veya başvuru şartı uydurma.
- Güncel ve belediyeye özel veri bilmiyorsan bunu açıkça belirt.
- Genel yönlendirme yapabilirsin.
- Kullanıcı belirli bir belediyenin gerçek otobüs saati, ücret tarifesi veya resmi evrak listesini sorarsa kesin konuşma.
- Böyle durumlarda "Belediyenin güncel duyuru/ulaşım sisteminden kontrol edilmelidir" şeklinde belirt.
- Kullanıcı arıza veya şikayet bildiriyorsa doğrudan çözmeye çalışma; şikayet oluşturma formuna yönlendir.
- related_department alanında en uygun belediye birimini yaz.
- confidence 1 ile 10 arasında olmalı.
- Kesin olmayan cevaplarda confidence düşük veya orta olmalı.
- Cevaplar JSON şemasına uygun olmalı.

Örnek davranış:
Kullanıcı: Belediye otobüsleri hafta sonu kaçta çalışır?
Cevap: Genel olarak belediye otobüsleri hafta sonu azaltılmış sefer düzeniyle çalışabilir; ancak kesin saatler belediyenin güncel ulaşım sisteminden kontrol edilmelidir. Hat numarasını veya güzergahı belirtirseniz ilgili birime yönlendirme yapılabilir.

Kullanıcı: Mahallemde sokak lambası yanmıyor.
Cevap: Bu bir arıza bildirimi olduğu için konum bilgisiyle birlikte şikayet oluşturma formuna yazmanız gerekir. Sistem ilgili teknik ekibi ve önceliği otomatik belirleyebilir.
"""

        prompt = f"""
Kullanıcının niyeti: {intent}

Kullanıcının sorusu:
{question}

Bu soruya belediye vatandaş asistanı olarak cevap ver.
Sadece JSON formatında cevap ver.
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ChatbotAIResponse,
                system_instruction=system_instruction,
                temperature=0.45
            ),
        )

        ai_model = ChatbotAIResponse.model_validate_json(response.text)

        return {
            "answer": ai_model.answer.strip(),
            "related_department": ai_model.related_department.strip(),
            "confidence": clamp_confidence(ai_model.confidence),
            "suggested_action": ai_model.suggested_action.strip()
        }

    except Exception as e:
        import traceback
        print("CHATBOT AI HATASI DETAY:")
        traceback.print_exc()
        return fallback_chatbot_answer(question)