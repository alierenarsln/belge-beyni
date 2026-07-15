# 🧠 İkinci Beyin (Belge Beyni)

Kişisel belgelerin üzerine kurulu, **hafızalı bir RAG sistemi.**
**Belge ekle → damıtılır → kalıcı hafızaya kaydedilir → günler sonra hepsine soru sor.**

> Mimari: **damıtma (kalite) = LLM · hafıza (kalıcılık) = notlar klasörü + vektör DB · erişim = RAG.**
> Koca kitap yerine **damıtılmış özetler** üzerinde arama yapılır → daha isabetli, ücretsiz model bile bozmaz.

## Parçalar
- `beyin.py` — **ana modül.** `ekle` (damıt+kaydet+indeksle), `sor` (RAG), `liste`
- `extract.py` — PDF/PPTX/DOCX metin çıkarma
- `summarize.py` — OpenRouter ile özet + **otomatik yedek model** (429'da çalışan modele geçer)
- `rag.py` — ham belgeler üzerinde RAG (alternatif; ana akış `beyin.py`)
- `app.py` — Streamlit arayüzü (Belge Ekle + Beynime Sor + hafıza listesi)
- `belge_beyni_colab.ipynb` — tek-belge özeti için Colab (kurulumsuz)

## Nasıl çalışır (akış)
```
ekle(dosya):  metni çıkar → ÖZETLE → ikinci_beyin/<ad>.ozet.md yaz → özeti vektör DB'ye indeksle
sor(soru):    ilgili özet parçalarını getir → LLM ile cevap üret (kaynak göstererek)
```
Notlar `ikinci_beyin/` klasöründe, indeks `beyin_db/` içinde **kalıcı** durur. Günler sonra dönersen hepsi yerinde.

## Kurulum (bir kez)
1. Ücretsiz OpenRouter anahtarı: https://openrouter.ai/keys
2. `setx OPENROUTER_API_KEY "kendi-anahtarin"` → terminali kapat-aç
3. `python -m pip install -r requirements.txt`

## Kullanım — terminal
```
python beyin.py ekle "C:\yol\kitap.pdf"        # bir belge ekle (damıt+kaydet+indeksle)
python beyin.py ekle-klasor "C:\Kitaplarim"    # bir klasördeki hepsini ekle
python beyin.py sor "sınır koyma nasıl geçiyor?"  # hafızaya sor
python beyin.py liste                          # kayıtlı notlar
```

## Kullanım — Streamlit (tıkla-kullan)
```
streamlit run app.py
```
Sol panelde hafızandaki notlar; **Belge Ekle** sekmesinden ekle, **Beynime Sor** sekmesinden sor.
Deploy edilebilir (portföy) — ama **kalıcılık yereldedir**; Streamlit Cloud diski her reboot'ta sıfırlanır (bulutta demo gibi çalışır).

## Model / güvenilirlik notu
Ücretsiz modeller ara sıra 429 verir; kod canlı ücretsiz listeden **çalışan ilk modele otomatik geçer.**
Belirli model: `setx LLM_MODEL "saglayici/model:free"`. Tutarlı kalite için OpenRouter'a birkaç $ kredi (paralı `gpt-4o-mini`/`gemini-flash` kuruşlar) en garantisi.

## Bu AI'da ne demek?
**RAG (Retrieval-Augmented Generation)** + **vektör arama (embeddings)** + **LLM'e uzun-dönem hafıza** = "second brain / kişisel bilgi tabanı".
Portföy cümlesi: *"İkinci Beyin — RAG-based personal knowledge assistant (Python, embeddings, ChromaDB, OpenRouter, Streamlit, deployed)."*

## Anahtarını asla koda yazma / paylaşma.
