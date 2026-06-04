from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

app = FastAPI(title="Akıllı Belediye Karar Destek API")

# Flutter'ın yerel ağdan bağlanabilmesi için CORS ayarı
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Flutter'a döneceğimiz JSON veri yapısı
class BelediyeAnalizModeli(BaseModel):
    departman: str = Field(description="Şikayetin atanacağı birim: 'Fen İşleri', 'Park Bahçeler', 'Zabıta', 'Çevre Koruma', 'Ulaşım'")
    aciliyet_skoru: int = Field(description="1 ile 10 arasında aciliyet derecesi. 10 en kritik durumdur.")
    ozet_metin: str = Field(description="Şikayetin tek cümlelik çok kısa ve net özeti.")
    mudahale_onerisi: str = Field(description="Belediye ekiplerine yönelik yapay zeka tarafından üretilen ilk aksiyon önerisi.")

class SikayetIstek(BaseModel):
    metin: str

# !!! DİKKAT: GOOGLE AI STUDIO'DAN ALDIĞIN KEY'İ BURAYA YAPIŞTIR !!!
client = genai.Client(api_key="AIzaSyAvOHcbHUoDnIublOSt2TgJO6w35MKU_aE")

@app.post("/sikayet-analiz", response_model=BelediyeAnalizModeli)
async def sikayet_analiz_et(istek: SikayetIstek):
    try:
        system_instruction = (
            "Sen akıllı bir belediye karar destek asistanısın. Vatandaşlardan gelen şikayet mesajlarını "
            "dikkatle incelemeli, doğru departmana yönlendirmeli, aciliyetini belirlemeli ve kurumsal bir özet çıkarmalısın."
        )
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"Şikayet Metni: {istek.metin}",
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=BelediyeAnalizModeli,
                system_instruction=system_instruction,
                temperature=0.1 
            ),
        )
        
        return BelediyeAnalizModeli.model_validate_json(response.text)
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Entegrasyon Hatası: {str(e)}")