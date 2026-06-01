[README.md](https://github.com/user-attachments/files/28481618/README.md)

# ISA PDF Generator

A simple Streamlit app that lets a user enter site information and generate a PDF using the structure of the provided ISA template.

## What it does
- Captures site information in a web form
- Generates a formatted PDF based on the ISA template structure
- Provides a **Download PDF** button immediately after generation

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Files
- `app.py` - Streamlit app and PDF generation logic
- `requirements.txt` - Python dependencies
- `logo.png` - optional logo extracted from the template (if available)

## Notes
- The PDF layout mirrors the sections found in the provided template.
- If `logo.png` is present in the same folder, the app will render it in the header.
