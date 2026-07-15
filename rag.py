"""Belge Beyni — bir klasordeki tum pdf/pptx/docx uzerinde soru-cevap (RAG).
Sohbet: OpenRouter (ucretsiz, otomatik yedek model).  Embedding: chromadb yerel (ucretsiz).
"""
import os, glob, sys, argparse
import chromadb
from extract import extract_text
from summarize import chat  # otomatik yedek-model sohbet fonksiyonu

def chunk(t, size=1500, ov=200):
    out = []; i = 0
    while i < len(t):
        out.append(t[i:i+size]); i += size - ov
    return [c for c in out if c.strip()]

def _col(db, create=False):
    client = chromadb.PersistentClient(path=db)  # embedding_function yok -> yerel MiniLM
    return client.get_or_create_collection("belgeler") if create else client.get_collection("belgeler")

def index(folder, db="belge_db"):
    col = _col(db, create=True)
    files = sum((glob.glob(os.path.join(folder, f"*.{e}")) for e in ("pdf", "pptx", "docx")), [])
    for f in files:
        try:
            text = extract_text(f)
        except Exception as e:
            print("Atlandi:", f, e); continue
        cs = chunk(text)
        col.add(ids=[f"{os.path.basename(f)}-{j}" for j in range(len(cs))],
                documents=cs,
                metadatas=[{"source": os.path.basename(f)} for _ in cs])
        print("Eklendi:", os.path.basename(f), len(cs), "parca")
    print("Toplam parca:", col.count())

def ask(q, db="belge_db", k=5):
    col = _col(db)
    r = col.query(query_texts=[q], n_results=k)  # yerel embedding ile arama
    ctx = "\n\n".join(r["documents"][0])
    srcs = ", ".join(sorted(set(m["source"] for m in r["metadatas"][0])))
    prompt = f"Asagidaki belge parcalarina dayanarak Turkce cevap ver. Emin degilsen belirt.\n\nBELGELER:\n{ctx}\n\nSORU: {q}"
    return chat(prompt), srcs

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd")
    i = sub.add_parser("index"); i.add_argument("folder")
    a = sub.add_parser("ask");   a.add_argument("query")
    args = ap.parse_args()
    if args.cmd == "index":
        index(args.folder)
    elif args.cmd == "ask":
        ans, srcs = ask(args.query); print(ans); print("\nKaynaklar:", srcs)
    else:
        ap.print_help()
