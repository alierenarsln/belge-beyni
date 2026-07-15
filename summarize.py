"""Tek belgeyi damit: OpenRouter (ucretsiz) ile yapilandirilmis ozet notu uret.
Ucretsiz modeller ara sira 429 (rate-limit) verir; bu yuzden canli ucretsiz
model listesinden CALISAN ILK modele otomatik gecer."""
import os, sys, requests
from extract import extract_text

# Istege bagli tercih model. Bos ise otomatik secilir. Or: setx LLM_MODEL "..."
MODEL = os.environ.get("LLM_MODEL")

TEMPLATE = """Asagidaki dokumani isle. Turkce, kisa ve uygulanabilir yaz. Tam olarak bu formatta:

## Cekirdek fikir (1 cumle)
## 5 anahtar nokta
## Aksiyon ciktilari (ben ne yapmaliyim? - madde madde)
## Acik sorular / belirsizlikler
## Bana ozel baglanti (kariyer / AI / kisisel gelisim hedefime nasil baglanir?)

DOKUMAN:
{content}
"""

def _client():
    from openai import OpenAI
    # max_retries=0: 429'da bekleyip ugrasma, hemen sonraki modele gecelim
    return OpenAI(base_url="https://openrouter.ai/api/v1",
                  api_key=os.environ["OPENROUTER_API_KEY"],
                  max_retries=0, timeout=60)

def free_models():
    """Canli ucretsiz model listesi (kucuk/hizli olanlar once)."""
    try:
        d = requests.get("https://openrouter.ai/api/v1/models", timeout=20).json()["data"]
        ids = [m["id"] for m in d if str(m.get("pricing", {}).get("prompt", "1")) in ("0", "0.0")]
        ids.sort(key=lambda x: ("70b" in x.lower() or "72b" in x.lower(), x))
    except Exception:
        ids = ["meta-llama/llama-3.3-70b-instruct:free"]
    if MODEL:
        ids = [MODEL] + [m for m in ids if m != MODEL]
    return ids

def chat(prompt):
    """Calisan ilk ucretsiz modelle yanit uret; hepsi mesgulse hata ver."""
    last = None
    for mid in free_models()[:12]:
        try:
            r = _client().chat.completions.create(
                model=mid, messages=[{"role": "user", "content": prompt}])
            print("Model:", mid)
            return r.choices[0].message.content
        except Exception as e:
            last = str(e)[:80]
    raise RuntimeError("Tum ucretsiz modeller su an mesgul: " + str(last))

def summarize(text):
    return chat(TEMPLATE.format(content=text[:120000]))

if __name__ == "__main__":
    path = sys.argv[1]
    note = summarize(extract_text(path))
    out = os.path.splitext(path)[0] + ".ozet.md"
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Ozet: {os.path.basename(path)}\n\n{note}\n")
    print("Yazildi:", out)
    print("\n" + note[:800])
