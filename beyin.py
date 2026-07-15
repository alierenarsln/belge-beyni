"""Ikinci Beyin — belge ekle (damit + kaydet + indeksle), sonra hepsine sor.

Akis:
  ekle(path)  -> metni cikar -> OZETLE -> ozeti .md olarak 'ikinci_beyin/' klasorune yaz
                 -> ozeti vektor db'ye indeksle (kalici)
  sor(soru)   -> ilgili ozet parcalarini getir -> cevap uret (RAG)

Damitma kaliteyi (OpenRouter, otomatik yedek model), klasor+db kaliciligi saglar.
Not: ozetler uzerinde arama yapariz (kisa/temiz) -> koca kitaba gore cok daha isabetli.
"""
import os, glob, sys, argparse, datetime
import chromadb
from extract import extract_text
from summarize import summarize, chat

NOTLAR = os.environ.get("BEYIN_NOTLAR", "ikinci_beyin")  # kalici ozet klasoru
DB     = os.environ.get("BEYIN_DB", "beyin_db")          # kalici vektor db

def _col(create=False):
    c = chromadb.PersistentClient(path=DB)  # embedding_function yok -> yerel MiniLM
    return c.get_or_create_collection("beyin") if create else c.get_collection("beyin")

def _chunk(t, size=1500, ov=200):
    out=[]; i=0
    while i < len(t):
        out.append(t[i:i+size]); i += size-ov
    return [x for x in out if x.strip()]

def ekle(path):
    """Belgeyi damit, ozeti kalici klasore yaz ve indeksle. (ozet, not_yolu) doner."""
    os.makedirs(NOTLAR, exist_ok=True)
    ad = os.path.splitext(os.path.basename(path))[0]
    print("Damitiliyor:", ad)
    ozet = summarize(extract_text(path))
    notyol = os.path.join(NOTLAR, ad + ".ozet.md")
    with open(notyol, "w", encoding="utf-8") as f:
        f.write(f"# {ad}\n\n_Kaynak: {os.path.basename(path)} - {datetime.date.today()}_\n\n{ozet}\n")
    col = _col(create=True)
    cs = _chunk(ozet)
    col.add(ids=[f"{ad}-{j}" for j in range(len(cs))],
            documents=cs, metadatas=[{"kaynak": ad} for _ in cs])
    print("Kaydedildi:", notyol, "| indekslenen parca:", len(cs), "| toplam:", col.count())
    return ozet, notyol

def ekle_klasor(folder):
    files = sum((glob.glob(os.path.join(folder, f"*.{e}")) for e in ("pdf","pptx","docx")), [])
    for f in files:
        try: ekle(f)
        except Exception as e: print("Atlandi:", f, e)

def sor(soru, k=6):
    """Hafizadaki (ozetlenmis) tum belgelere dayanarak cevap uret."""
    col = _col()
    r = col.query(query_texts=[soru], n_results=k)
    ctx = "\n\n".join(r["documents"][0])
    kaynaklar = ", ".join(sorted(set(m["kaynak"] for m in r["metadatas"][0])))
    prompt = ("Asagida kisisel bilgi tabanindan (kitap/belge ozetleri) ilgili parcalar var. "
              "Bunlara dayanarak Turkce, net ve tekrarsiz cevap ver. Emin degilsen belirt.\n\n"
              f"NOTLAR:\n{ctx}\n\nSORU: {soru}")
    return chat(prompt), kaynaklar

def liste():
    if not os.path.isdir(NOTLAR): return []
    return sorted(os.path.basename(f) for f in glob.glob(os.path.join(NOTLAR, "*.md")))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Ikinci Beyin")
    sub = ap.add_subparsers(dest="cmd")
    e  = sub.add_parser("ekle");        e.add_argument("path")
    ek = sub.add_parser("ekle-klasor"); ek.add_argument("folder")
    s  = sub.add_parser("sor");         s.add_argument("soru")
    sub.add_parser("liste")
    a = ap.parse_args()
    if a.cmd == "ekle": ekle(a.path)
    elif a.cmd == "ekle-klasor": ekle_klasor(a.folder)
    elif a.cmd == "sor":
        cev, kay = sor(a.soru); print(cev); print("\nKaynaklar:", kay)
    elif a.cmd == "liste":
        ns = liste(); print(f"{len(ns)} not:"); [print(" -", n) for n in ns]
    else: ap.print_help()
