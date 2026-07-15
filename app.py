"""Belge Beyni — Streamlit web arayuzu.
Calistir:  streamlit run app.py
Gerekli:   OPENROUTER_API_KEY ortam degiskeni ayarli olmali.
"""
import os, tempfile
import streamlit as st

from extract import extract_text
from summarize import summarize
import rag

st.set_page_config(page_title="Belge Beyni", page_icon="🧠", layout="wide")
st.title("🧠 Belge Beyni")
st.caption("PDF / PowerPoint / Word belgelerini ozetle veya bir klasoru 'beyne' cevirip soru sor.")

# Streamlit Cloud'da Secrets -> ortam degiskeni (yerelde etkisi yok)
try:
    if "OPENROUTER_API_KEY" in st.secrets:
        os.environ["OPENROUTER_API_KEY"] = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    pass

# --- API anahtari kontrolu ---
if not os.environ.get("OPENROUTER_API_KEY"):
    st.error(
        "OPENROUTER_API_KEY ayarli degil.\n\n"
        "Terminalde `setx OPENROUTER_API_KEY \"kendi-anahtarin\"` yap, "
        "sonra terminali kapatip acarak uygulamayi yeniden baslat.\n\n"
        "Ucretsiz anahtar: https://openrouter.ai/keys"
    )
    st.stop()

tab1, tab2 = st.tabs(["📄 Tek Belge Ozeti", "🗂️ Klasor Beyni (RAG)"])

# ================= TAB 1: tek belge ozeti =================
with tab1:
    st.subheader("Bir belge yukle, yapilandirilmis ozet al")
    up = st.file_uploader("PDF, PPTX veya DOCX", type=["pdf", "pptx", "docx"])
    if up is not None and st.button("Ozetle", type="primary", key="btn_sum"):
        suffix = os.path.splitext(up.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(up.getbuffer())
            tmp_path = tmp.name
        try:
            with st.spinner("Metin cikariliyor + ozetleniyor..."):
                text = extract_text(tmp_path)
                note = summarize(text)
            st.markdown(note)
            st.download_button(
                "⬇️ Ozeti indir (.md)",
                data=f"# Ozet: {up.name}\n\n{note}\n",
                file_name=os.path.splitext(up.name)[0] + ".ozet.md",
                mime="text/markdown",
            )
        except Exception as e:
            st.error(f"Hata: {e}")
        finally:
            os.unlink(tmp_path)

# ================= TAB 2: klasor RAG =================
with tab2:
    st.subheader("Bir klasordeki tum belgeleri indeksle, hepsine soru sor")
    folder = st.text_input("Klasor yolu", placeholder=r"C:\Users\Alier\Belgelerim")
    if folder and st.button("Klasoru indeksle", key="btn_idx"):
        if not os.path.isdir(folder):
            st.error("Klasor bulunamadi. Yolu kontrol et.")
        else:
            with st.spinner("Belgeler indeksleniyor (ilk seferde biraz surer)..."):
                try:
                    rag.index(folder)
                    st.success("Indeks hazir. Asagidan soru sorabilirsin.")
                except Exception as e:
                    st.error(f"Indeksleme hatasi: {e}")

    st.divider()
    q = st.text_input("Soru sor", placeholder="Or: Sinir konusu belgelerde nasil geciyor?")
    if q and st.button("Sor", type="primary", key="btn_ask"):
        with st.spinner("Araniyor..."):
            try:
                ans, srcs = rag.ask(q)
                st.markdown(ans)
                st.caption(f"Kaynaklar: {srcs}")
            except Exception as e:
                st.error(f"Once bir klasor indeksle. ({e})")
