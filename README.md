# 🧠 Belge Beyni

PDF / PowerPoint / Word belgelerini **özetle** ve bir klasördeki **tüm belgelere soru sor** (RAG).
Sohbet için **OpenRouter** (ücretsiz), embedding için **yerel model** (chromadb MiniLM — sınırsız, API yok).

## Ne var
- `extract.py` — PDF/PPTX/DOCX metin çıkarma (PPT konuşmacı notları dahil)
- `summarize.py` — tek belgeyi yapılandırılmış özete çevirir → `<isim>.ozet.md`
- `rag.py` — bir klasörü indeksle + hepsine soru sor
- `app.py` — Streamlit web arayüzü (tıkla-kullan)
- `belge_beyni_colab.ipynb` — Google Colab (sıfır kurulum)

## API anahtarı (bir kez — sen kur, kimseyle paylaşma)
1. Ücretsiz OpenRouter anahtarı al: https://openrouter.ai/keys
2. Windows'ta ayarla:
   ```
   setx OPENROUTER_API_KEY "kendi-anahtarin"
   ```
3. Terminali **kapat, yeniden aç** (setx yeni pencerede geçerli olur).

Model varsayılanı: `meta-llama/llama-3.3-70b-instruct:free` (ücretsiz, çok dilli).
Değiştirmek istersen: `setx LLM_MODEL "baska/model:free"` — güncel liste: https://openrouter.ai/models?q=free

## Kurulum
```
python -m pip install -r requirements.txt
```

## Kullanım A — terminal
```
python summarize.py "C:\yol\belge.pdf"
python rag.py index "C:\Belgelerim"
python rag.py ask "sorum..."
```

## Kullanım B — Streamlit (tıkla-kullan)
```
streamlit run app.py
```
İki sekme: **Tek Belge Özeti** (sürükle-bırak) ve **Klasör Beyni (RAG)**.
Deploy: Streamlit Community Cloud → Secrets'e `OPENROUTER_API_KEY` ekle (portföy için ideal).
Not: bulutta RAG'in "klasör yolu" seçeneği çalışmaz (sunucu senin C:\ klasörünü göremez); bulutta tek-belge özeti sekmesini kullan.

## Kullanım C — Google Colab (kurulum yok)
`belge_beyni_colab.ipynb`'yi https://colab.research.google.com → File → Upload notebook ile aç,
hücreleri sırayla çalıştır: paket kur → anahtar gir → beyni yükle → dosya seç.

## Notlar
- İlk RAG çalıştırmasında yerel embedding modeli (~80MB) bir kez iner, sonra çevrimdışı çalışır.
- OpenRouter ücretsiz katman: günde ~50 istek (özet/soru için fazlasıyla yeter). Model "not found" derse LLM_MODEL'i güncel bir `:free` modelle değiştir.
- Anahtarını asla koda yazma / paylaşma.

## Otomatik yedek model (429 cozumu)
Ucretsiz modeller ara sira "429 rate-limit" verir. Kod bunu bekler: canli ucretsiz
model listesini ceker ve **calisan ilk modele otomatik gecer** (max_retries=0). Yani
takilmaz. Belirli bir model dayatmak istersen `setx LLM_MODEL "saglayici/model:free"`.
