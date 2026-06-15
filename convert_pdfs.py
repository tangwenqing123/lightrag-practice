"""
Convert a selection of 逻辑思维100讲 PDFs to TXT for testing
"""
import os, glob
from pypdf import PdfReader

src_dir = r"C:\Users\25714\Desktop\总结\个人知识整理\365本听书内容整理\万维刚\逻辑思维100讲"
out_dir = r"C:\Users\25714\Desktop\新项目\lightrag-practice\inputs"

# Pick first 5 PDFs
pdfs = sorted(glob.glob(os.path.join(src_dir, "*.pdf")))[:5]
print(f"Found {len(pdfs)} PDFs")

for pdf_path in pdfs:
    base = os.path.basename(pdf_path)
    out_name = os.path.splitext(base)[0] + ".txt"
    out_path = os.path.join(out_dir, out_name)

    try:
        reader = PdfReader(pdf_path)
        pages = []
        for p in reader.pages:
            t = p.extract_text()
            if t:
                pages.append(t)
        text = "\n\n".join(pages)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"  {out_name}: {len(text):6d} chars ({len(pages)} pages)")
    except Exception as e:
        print(f"  {base}: ERROR - {e}")

print("\nDone! Files in inputs/:")
for f in sorted(os.listdir(out_dir)):
    sz = os.path.getsize(os.path.join(out_dir, f))
    print(f"  {f}: {sz} bytes")
