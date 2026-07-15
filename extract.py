"""Belge metni çıkarma — PDF, PPTX, DOCX."""
import sys, os

def extract_pdf(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    return "\n".join((p.extract_text() or "") for p in reader.pages)

def extract_pptx(path):
    from pptx import Presentation
    prs = Presentation(path)
    out = []
    for i, slide in enumerate(prs.slides, 1):
        out.append(f"--- Slayt {i} ---")
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text_frame.text.strip():
                out.append(shape.text_frame.text)
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame.text
            if notes.strip():
                out.append(f"[Notlar] {notes}")
    return "\n".join(out)

def extract_docx(path):
    import docx
    d = docx.Document(path)
    return "\n".join(p.text for p in d.paragraphs if p.text.strip())

def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":  return extract_pdf(path)
    if ext == ".pptx": return extract_pptx(path)
    if ext == ".docx": return extract_docx(path)
    raise ValueError(f"Desteklenmeyen format: {ext} (pdf/pptx/docx)")

if __name__ == "__main__":
    t = extract_text(sys.argv[1])
    print(f"[{len(t)} karakter]\n"); print(t[:1500])
