"""Ikinci Beyin — Streamlit arayuzu.
Belge ekle -> damitilir + hafizaya kaydedilir -> gunler sonra hepsine soru sor.
Calistir: streamlit run app.py   (Gerekli: OPENROUTER_API_KEY)
Not: Kalicilik YERELDE gecerlidir; Streamlit Cloud'da disk her yeniden baslatmada sifirlanir (demo).
"""
import os, tempfile
import streamlit as st

# Streamlit Cloud: Secrets -> ortam degiskeni
try:
    if "OPENROUTER_API_KEY" in st.secrets:
        os.environ["OPENROUTER_API_KEY"] = st.secrets["OPENROUTER_API_KEY"]
except Exception:
    pass

from extract import extract_text
import beyin

st.set_page_config(page_title="Ikinci Beyin", page_icon="🧠", layout="wide")
st.title("🧠 Ikinci Beyin")
st.caption("Belge ekle → damıtılır + hafızaya kaydedilir → günler sonra hepsine soru sor.")

if not os.environ.get("OPENROUTER_API_KEY"):
    st.error(
        "OPENROUTER_API_KEY ayarli degil.\n\n"
        "Yerelde: `setx OPENROUTER_API_KEY \"anahtarin\"` (sonra terminali kapat-ac).\n"
        "Streamlit Cloud'da: Settings → Secrets.\n\n"
        "Ucretsiz anahtar: https://openrouter.ai/keys"
    )
    st.stop()

with st.sidebar:
    st.header("📚 Hafıza")
    notlar = beyin.liste()
    st.metric("Kayıtlı not", len(notlar))
    for n in notlar:
        st.write("• " + n.replace(".ozet.md", ""))
    st.caption("Notlar `ikinci_beyin/` klasörüne yazılır (yerelde kalıcı).")

tab1, tab2 = st.tabs(["📥 Belge Ekle", "🧠 Beynime Sor"])

# ---- Belge ekle: damit + kaydet + indeksle ----
with tab1:
    st.subheader("Bir belge ekle — damıtılıp hafızaya kaydedilsin")
    up = st.file_uploader("PDF, PPTX veya DOCX", type=["pdf", "pptx", "docx"])
    if up is not None and st.button("Ekle ve damıt", type="primary"):
        suffix = os.path.splitext(up.name)[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(up.getbuffer()); tmp_path = tmp.name
        # gercek ad ile kaydetmek icin gecici dosyayi orijinal isimle kopyala
        real_path = os.path.join(tempfile.gettempdir(), up.name)
        os.replace(tmp_path, real_path)
        try:
            with st.spinner("Damıtılıyor + hafızaya işleniyor..."):
                ozet, notyol = beyin.ekle(real_path)
            st.success(f"Hafızaya eklendi: {os.path.basename(notyol)}")
            st.markdown(ozet)
            st.download_button("⬇️ Özeti indir (.md)",
                               data=f"# {up.name}\n\n{ozet}\n",
                               file_name=os.path.splitext(up.name)[0] + ".ozet.md",
                               mime="text/markdown")
        except Exception as e:
            st.error(f"Hata: {e}")
        finally:
            if os.path.exists(real_path): os.unlink(real_path)

# ---- Beynime sor: tum notlar uzerinde RAG ----
with tab2:
    st.subheader("Hafızandaki tüm belgelere sor")
    if not beyin.liste():
        st.info("Henüz not yok. Önce 'Belge Ekle' sekmesinden bir şeyler ekle.")
    q = st.text_input("Sorunu yaz", placeholder="Ör: Sınır koyma konusu notlarımda nasıl geçiyor?")
    if q and st.button("Sor", type="primary"):
        with st.spinner("Hafıza taranıyor..."):
            try:
                cev, kay = beyin.sor(q)
                st.markdown(cev)
                st.caption("Kaynaklar: " + kay)
            except Exception as e:
                st.error(f"Önce belge ekle. ({e})")
