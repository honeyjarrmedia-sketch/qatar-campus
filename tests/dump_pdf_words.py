"""Write the words pdfplumber reads on the receipts pages of named statements.

Diagnostic only: used to see why a payment line printed on a statement was
not read. Names come from pipeline/.debug-pdfs (one PDF file name per line).
Output: data/reports/debug_pdf_words.json
"""
import json
import re
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parent.parent
names = [l.strip() for l in (ROOT / "pipeline" / ".debug-pdfs").read_text().splitlines()
         if l.strip() and not l.startswith("#")]
out = {}
for name in names:
    hits = list((ROOT / "raw" / "fara_docs").glob(f"*/{name}"))
    if not hits:
        out[name] = "not downloaded"
        continue
    pages = {}
    with pdfplumber.open(hits[0]) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            if re.search(r"RECEIPTS", text, re.I) or re.search(r"Appendix", text, re.I):
                pages[i + 1] = [{k: (round(w[k], 1) if k != "text" else w[k])
                                 for k in ("text", "x0", "x1", "top")}
                                for w in page.extract_words()]
    out[name] = pages
(ROOT / "data" / "reports").mkdir(parents=True, exist_ok=True)
(ROOT / "data" / "reports" / "debug_pdf_words.json").write_text(json.dumps(out, indent=1))
