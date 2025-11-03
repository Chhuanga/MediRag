import streamlit as st
import pdfplumber
import pandas as pd
import re
import io
from PIL import Image
import pytesseract
from datetime import datetime

st.set_page_config(page_title="Agentic RAG — Health Report Analyzer (MVP)", layout="wide")

# DISCLAIMER 
st.markdown(
    "<div style='background:#fff3cd;padding:12px;border-radius:6px;border:1px solid #ffeeba'>"
    "<strong>Disclaimer:</strong> This tool is for educational purposes only and is not a medical device. "
    "It does <em>not</em> provide diagnoses. Consult a licensed clinician for medical advice."
    "</div>",
    unsafe_allow_html=True,
)

st.title("Health Report Analyzer — MVP (Sprint 1)")
st.write("Upload a PDF/CSV/image of a lab report. The app will try to extract test names, values and reference ranges (basic heuristics).")

# -------------------------
# Helper: parse lines for lab results
# -------------------------
float_re = r"[+-]?(?:\d{1,3}(?:,\d{3})*|\d+)(?:\.\d+)?"
# pattern1: "TestName   12.3  mg/dL   10.0 - 20.0"
pattern1 = re.compile(rf'([\w /()\-\+%μµ\.]+?)\s+({float_re})\s*([A-Za-z/%μµ\._]*)\s+({float_re})\s*-\s*({float_re})', re.UNICODE)
# pattern2: "TestName: 12.3 mg/dL (10-20)"
pattern2 = re.compile(rf'([\w /()\-\+%μµ\.]+?)[:\s]+\(?({float_re})\s*([A-Za-z/%μµ\._]*)\)?\s*(?:\(?({float_re})\s*[-–]\s*({float_re})\)?)', re.UNICODE)
# pattern3: CSV-like "Test,Result,Units,Ref"
# fallback: try to extract single value lines "Hemoglobin 12.1 g/dL"
pattern3 = re.compile(rf'([\w /()\-\+%μµ\.]+?)\s+({float_re})\s*([A-Za-z/%μµ\._]*)', re.UNICODE)

def parse_lab_text(text):
    results = []
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    for ln in lines:
        # try pattern1
        m = pattern1.search(ln)
        if m:
            test = m.group(1).strip()
            val = m.group(2).replace(',', '')
            units = m.group(3).strip() or None
            low = m.group(4).replace(',', '')
            high = m.group(5).replace(',', '')
            try:
                results.append({
                    "test": test,
                    "value": float(val),
                    "units": units,
                    "ref_low": float(low),
                    "ref_high": float(high),
                    "raw": ln
                })
                continue
            except:
                pass
        # try pattern2
        m = pattern2.search(ln)
        if m:
            test = m.group(1).strip()
            val = m.group(2).replace(',', '')
            units = m.group(3).strip() or None
            low = m.group(4).replace(',', '') if m.group(4) else None
            high = m.group(5).replace(',', '') if m.group(5) else None
            try:
                results.append({
                    "test": test,
                    "value": float(val),
                    "units": units,
                    "ref_low": float(low) if low else None,
                    "ref_high": float(high) if high else None,
                    "raw": ln
                })
                continue
            except:
                pass
        # try pattern3 (single value)
        m = pattern3.search(ln)
        if m:
            test = m.group(1).strip()
            val = m.group(2).replace(',', '')
            units = m.group(3).strip() or None
            try:
                results.append({
                    "test": test,
                    "value": float(val),
                    "units": units,
                    "ref_low": None,
                    "ref_high": None,
                    "raw": ln
                })
            except:
                pass
    return results
    
uploaded = st.file_uploader("Upload lab report (PDF / CSV / PNG / JPG)", type=["pdf","csv","png","jpg","jpeg"])
if uploaded is None:
    st.info("Upload a sample PDF/CSV/image to begin. You can use the sample CSV below (click 'Use sample').")
else:
    fname = uploaded.name
    st.write(f"**Uploaded:** {fname}")

    if fname.lower().endswith(".csv"):
        try:
            df = pd.read_csv(uploaded)
            st.subheader("CSV preview")
            st.dataframe(df)
            # Try to guess columns
            st.success("CSV read successfully. If columns look like 'Test/Result/Units/Ref', we will use them.")
        except Exception as e:
            st.error(f"Failed to read CSV: {e}")

    elif fname.lower().endswith((".png",".jpg","jpeg")):
        try:
            image = Image.open(uploaded).convert("RGB")
            st.image(image, caption="Uploaded image", use_column_width=True)
            txt = pytesseract.image_to_string(image)
            st.subheader("OCR extracted text (preview)")
            st.text_area("Extracted text", txt, height=300)
            parsed = parse_lab_text(txt)
            st.subheader("Parsed results (heuristic)")
            if parsed:
                df = pd.DataFrame(parsed)
                st.dataframe(df)
                csv_bytes = df.to_csv(index=False).encode('utf-8')
                st.download_button("Download extracted CSV", data=csv_bytes, file_name="extracted_lab_results.csv")
            else:
                st.warning("No structured lab lines detected. Try a clearer scan or use sample CSV.")
        except Exception as e:
            st.error(f"OCR failed: {e}")

    else:  # PDF
        try:
            raw_text = ""
            with pdfplumber.open(uploaded) as pdf:
                for p in pdf.pages:
                    raw_text += p.extract_text() or "\n"
            st.subheader("Raw extracted text (first 2 pages preview)")
            st.text_area("Raw text", "\n".join(raw_text.splitlines()[:400]), height=300)
            parsed = parse_lab_text(raw_text)
            st.subheader("Parsed results (heuristic)")
            if parsed:
                df = pd.DataFrame(parsed)
                st.dataframe(df)
                csv_bytes = df.to_csv(index=False).encode('utf-8')
                st.download_button("Download extracted CSV", data=csv_bytes, file_name="extracted_lab_results.csv")
            else:
                st.warning("No structured lab lines detected. Try the sample CSV, or upload a clearer report (scanned PDFs may need OCR).")
        except Exception as e:
            st.error(f"PDF parsing failed: {e}")

# -------------------------
# Sample CSV for quick testing
# -------------------------
st.markdown("---")
st.subheader("Sample CSV (for quick testing)")
if st.button("Use sample CSV"):
    sample = """test,result,units,ref_low,ref_high
Hemoglobin,12.1,g/dL,13.5,17.5
WBC,6.4,10^3/uL,4.0,11.0
Potassium,5.8,mEq/L,3.7,5.2
Glucose,98,mg/dL,70,99
ALT,32,U/L,7,56
"""
    st.download_button("Download sample CSV", data=sample, file_name="sample_lab.csv", mime="text/csv")
    st.info("Download opened. Re-upload the CSV to test parsing/visualization.")

# -------------------------
# Footer
# -------------------------
st.markdown(
    "<small>Built as an MVP for an Agentic-RAG Health Report Analyzer — parsing heuristics are intentionally conservative. "
    "Next: build a vector knowledge base, retrieval prompts, and agentic orchestration.</small>",
    unsafe_allow_html=True
)