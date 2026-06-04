Bu paket DB-only stabil sürümdür.

ÖNEMLİ:
1) Zipi klasöre çıkar.
2) Eski script.js dosyasını kesinlikle kullanma.
3) Tarayıcıda Ctrl+F5 yap.
4) Backend açık olmalı: uvicorn main:app --reload

Demo şikayet listesi kaldırıldı.
index.html aktif şikayet listesi: GET /complaints?order=desc&limit=20
Vatandaş haritası: GET /dashboard/overview -> heatmap
Belediye paneli: GET /complaints ve GET /dashboard/overview
