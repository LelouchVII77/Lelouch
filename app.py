
import io
from datetime import datetime
import streamlit as st
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib import utils
from zipfile import ZipFile
from pathlib import Path

APP_TITLE = "ISA PDF Generator"
COMPANY_HEADER = [
    "IHS South Africa",
    "2nd Floor, 6 Parks Boulevard",
    "Oxford Parks",
    "199 Oxford Road",
    "Rosebank, 2196",
    "Gauteng, South Africa",
]

DEFAULTS = {
    "commencement_date": "01 October 2025",
    "expiry_date_lease_schedule": "31 August 2035",
    "expiry_date_principal_lease": "N/A",
    "optional_renewal_period": "N/A",
    "escalation_frequency": "Annually",
    "first_escalation_date": "01 January 2026",
    "escalation_rate": "As per Part 2, Clause 1.2 of the IHS MLA",
    "access_hours": "All Hours",
    "supplier": "IHS Towers South Africa (Pty) Ltd",
    "payee_name": "IHS Towers South Africa (Pty) Ltd",
    "colo_or_additional_equipment": "Additional Equipment",
    "electricity_amount": "METERED",
    "notes": "Both parties agree and accept that the term of this Lease Schedule exceeds the term of the lease between IHS and the landlord on which the IHS site is situated. In the event of IHS not being able to successfully conclude a renewal of lease with the landlord, and having to vacate the site, this Lease Schedule will be terminated with no penalties applicable to any of the two parties. All conditions as per the Settlement agreement.",
    "party_1": "IHS Towers South Africa (PTY) LTD",
    "party_2": "VODACOM (PTY) LTD",
    "party_1_reg": "2021/155147/07",
    "party_2_reg": "1993/00367/07",
    "agreement_type": "INDIVIDUAL SITE AGREEMENT",
    "rental_amount": "R7 145.00",
    "total_amount": "R7 145.00",
}

FIELD_SECTIONS = {
    "Site Information": [
        ("IHS SITE NUMBER", "ihs_site_number"),
        ("IHS SITE NAME", "ihs_site_name"),
        ("IHS REGION", "ihs_region"),
        ("VODACOM SITE NUMBER", "vodacom_site_number"),
        ("VODACOM REGION", "vodacom_region"),
        ("VODACOM SITE NAME", "vodacom_site_name"),
        ("SITE ADDRESS", "site_address"),
        ("DESCRIPTION OF EQUIPMENT", "equipment_description"),
    ],
    "CO": [
        ("COMMENCEMENT DATE", "commencement_date"),
        ("EXPIRY DATE (LEASE SCHEDULE)", "expiry_date_lease_schedule"),
        ("EXPIRY DATE (PRINCIPAL LEASE)", "expiry_date_principal_lease"),
        ("OPTIONAL RENEWAL PERIOD", "optional_renewal_period"),
        ("ESCALATION FREQUENCY", "escalation_frequency"),
        ("FIRST ESCALATION DATE", "first_escalation_date"),
        ("ESCALATION RATE", "escalation_rate"),
        ("ACCESS HOURS FOR CONSTRUCTION AND MAINTENANCE PURPOSES", "access_hours"),
    ],
    "Electricity Supplier": [
        ("SUPPLIER", "supplier"),
        ("PAYEE NAME", "payee_name"),
    ],
    "Commercial": [
        ("COLO SPACE/ ADDITIONAL EQUIPMENT", "colo_or_additional_equipment"),
        ("SITE TYPE", "site_type"),
        ("RENTAL AMOUNT: COLO FEES OR ADDITIONAL EQUIPMENT FEES: 5G Application (1.20 Square)", "rental_amount"),
        ("ELECTRICITY AMOUNT", "electricity_amount"),
        ("TOTAL", "total_amount"),
    ],
    "Notes": [
        ("NOTES", "notes"),
    ],
}

SIGNATURE_FIELDS = [
    ("vodacom_signed_at", "Vodacom - Signed at"),
    ("vodacom_signed_day", "Vodacom - Day"),
    ("vodacom_signed_month_year", "Vodacom - Month and Year"),
    ("vodacom_witness", "Vodacom - Witness"),
    ("vodacom_signatory", "Vodacom - For and on behalf of VODACOM (PTY) LTD"),
    ("ihs_signed_at", "IHS - Signed at"),
    ("ihs_signed_day", "IHS - Day"),
    ("ihs_signed_month_year", "IHS - Month and Year"),
    ("ihs_witness", "IHS - Witness"),
    ("ihs_signatory", "IHS - For and on behalf of IHS Towers South Africa (PTY) LTD"),
]


def safe_logo_path():
    candidates = [Path("logo.png"), Path("ihs_logo.png"), Path("template_logo.png")]
    for p in candidates:
        if p.exists():
            return p
    return None


def fit_image(path, max_width=70*mm, max_height=25*mm):
    img = utils.ImageReader(str(path))
    iw, ih = img.getSize()
    ratio = min(max_width / iw, max_height / ih)
    return Image(str(path), width=iw*ratio, height=ih*ratio)


def build_pdf(data: dict) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=12*mm,
        leftMargin=12*mm,
        topMargin=10*mm,
        bottomMargin=12*mm,
    )

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Small", fontSize=8, leading=10))
    styles.add(ParagraphStyle(name="TitleCenter", fontSize=12, leading=14, alignment=TA_CENTER, spaceAfter=4))
    styles.add(ParagraphStyle(name="Section", fontSize=9, leading=11, alignment=TA_LEFT, textColor=colors.black))
    styles.add(ParagraphStyle(name="Body", fontSize=8.5, leading=10.5))

    story = []

    logo = safe_logo_path()
    header_left = Paragraph("<br/>".join(COMPANY_HEADER), styles["Small"])
    if logo:
        header = Table([[header_left, fit_image(logo)]], colWidths=[120*mm, 58*mm])
    else:
        header = Table([[header_left, Paragraph("", styles["Body"]) ]], colWidths=[120*mm, 58*mm])
    header.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 0),
        ("RIGHTPADDING", (0,0), (-1,-1), 0),
        ("TOPPADDING", (0,0), (-1,-1), 0),
        ("BOTTOMPADDING", (0,0), (-1,-1), 0),
    ]))
    story.append(header)
    story.append(Spacer(1, 3*mm))

    story.append(Paragraph(DEFAULTS["agreement_type"], styles["TitleCenter"]))
    line_1 = f'<b>{data.get("party_1", DEFAULTS["party_1"])}</b> Between <b>{data.get("party_2", DEFAULTS["party_2"])}</b>'
    line_2 = f'Reg. no: <b>{data.get("party_1_reg", DEFAULTS["party_1_reg"])}</b> and Reg. no: <b>{data.get("party_2_reg", DEFAULTS["party_2_reg"])}</b>'
    story.append(Paragraph(line_1, styles["Body"]))
    story.append(Paragraph(line_2, styles["Body"]))
    story.append(Spacer(1, 3*mm))

    rows = [[Paragraph('<b>INDIVIDUAL SITE AGREEMENT</b>', styles['Body']), '']]
    rows.append([Paragraph('<b>SITE INFORMATION</b>', styles['Body']), ''])
    for section, fields in FIELD_SECTIONS.items():
        if section not in ["Site Information"]:
            rows.append([Paragraph(f'<b>{section.upper()}</b>', styles['Body']), ''])
        for label, key in fields:
            value = str(data.get(key, "") or "")
            rows.append([Paragraph(label + ':', styles['Body']), Paragraph(value.replace('
','<br/>'), styles['Body'])])

    table = Table(rows, colWidths=[75*mm, 103*mm], repeatRows=2)
    table.setStyle(TableStyle([
        ("SPAN", (0,0), (1,0)),
        ("SPAN", (0,1), (1,1)),
        ("BACKGROUND", (0,0), (1,1), colors.HexColor('#E6F0EA')),
        ("BACKGROUND", (0,2), (1,2), colors.whitesmoke),
        ("GRID", (0,0), (-1,-1), 0.5, colors.black),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 4),
        ("RIGHTPADDING", (0,0), (-1,-1), 4),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
    ]))
    for idx, row in enumerate(rows):
        if idx > 1 and row[1] == '':
            table.setStyle(TableStyle([
                ("SPAN", (0, idx), (1, idx)),
                ("BACKGROUND", (0, idx), (1, idx), colors.whitesmoke),
            ]))
    story.append(table)
    story.append(Spacer(1, 4*mm))

    # signature blocks adapted from template text
    sig_rows = [
        [Paragraph('<b>SIGNED AT</b>', styles['Body']), Paragraph(data.get('vodacom_signed_at','__________________'), styles['Body']), Paragraph('<b>ON THIS</b>', styles['Body']), Paragraph(data.get('vodacom_signed_day','_____'), styles['Body']), Paragraph('<b>DAY OF</b>', styles['Body']), Paragraph(data.get('vodacom_signed_month_year','________________________________'), styles['Body'])],
        [Paragraph(data.get('vodacom_witness','_____________________________'), styles['Body']), '', '', '', '', Paragraph(data.get('vodacom_signatory','FOR AND ON BEHALF OF VODACOM (PTY) LTD'), styles['Body'])],
        [Paragraph('<b>WITNESS</b>', styles['Body']), '', '', '', '', Paragraph('<b>FOR AND ON BEHALF OF VODACOM (PTY) LTD</b>', styles['Body'])],
        [Paragraph('<b>SIGNED AT</b>', styles['Body']), Paragraph(data.get('ihs_signed_at','__________________'), styles['Body']), Paragraph('<b>ON THIS</b>', styles['Body']), Paragraph(data.get('ihs_signed_day','_____'), styles['Body']), Paragraph('<b>DAY OF</b>', styles['Body']), Paragraph(data.get('ihs_signed_month_year','________________________________'), styles['Body'])],
        [Paragraph(data.get('ihs_witness','_____________________________'), styles['Body']), '', '', '', '', Paragraph(data.get('ihs_signatory','FOR AND ON BEHALF OF IHS Towers South Africa (PTY) LTD'), styles['Body'])],
        [Paragraph('<b>WITNESS</b>', styles['Body']), '', '', '', '', Paragraph('<b>FOR AND ON BEHALF OF IHS Towers South Africa (PTY) LTD</b>', styles['Body'])],
    ]
    sig_table = Table(sig_rows, colWidths=[28*mm, 32*mm, 18*mm, 18*mm, 18*mm, 64*mm])
    sig_table.setStyle(TableStyle([
        ("LINEBELOW", (1,0), (1,0), 0.5, colors.black),
        ("LINEBELOW", (3,0), (3,0), 0.5, colors.black),
        ("LINEBELOW", (5,0), (5,0), 0.5, colors.black),
        ("LINEBELOW", (0,1), (0,1), 0.5, colors.black),
        ("LINEBELOW", (5,1), (5,1), 0.5, colors.black),
        ("LINEBELOW", (1,3), (1,3), 0.5, colors.black),
        ("LINEBELOW", (3,3), (3,3), 0.5, colors.black),
        ("LINEBELOW", (5,3), (5,3), 0.5, colors.black),
        ("LINEBELOW", (0,4), (0,4), 0.5, colors.black),
        ("LINEBELOW", (5,4), (5,4), 0.5, colors.black),
        ("LEFTPADDING", (0,0), (-1,-1), 2),
        ("RIGHTPADDING", (0,0), (-1,-1), 2),
        ("TOPPADDING", (0,0), (-1,-1), 4),
        ("BOTTOMPADDING", (0,0), (-1,-1), 4),
        ("VALIGN", (0,0), (-1,-1), 'BOTTOM'),
    ]))
    story.append(sig_table)
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph('2/2', styles['Small']))

    doc.build(story)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf


def main():
    st.set_page_config(page_title=APP_TITLE, layout="wide")
    st.title(APP_TITLE)
    st.caption("Enter site information, generate a PDF using the ISA template structure, and download it instantly.")

    with st.form("isa_form"):
        st.subheader("Agreement parties")
        c1, c2 = st.columns(2)
        with c1:
            party_1 = st.text_input("Party 1", value=DEFAULTS["party_1"])
            party_1_reg = st.text_input("Party 1 Reg. no", value=DEFAULTS["party_1_reg"])
        with c2:
            party_2 = st.text_input("Party 2", value=DEFAULTS["party_2"])
            party_2_reg = st.text_input("Party 2 Reg. no", value=DEFAULTS["party_2_reg"])

        form_data = {
            "party_1": party_1,
            "party_2": party_2,
            "party_1_reg": party_1_reg,
            "party_2_reg": party_2_reg,
        }

        for section, fields in FIELD_SECTIONS.items():
            st.subheader(section)
            for label, key in fields:
                default = DEFAULTS.get(key, "")
                if key in {"site_address", "equipment_description", "notes", "escalation_rate"}:
                    form_data[key] = st.text_area(label, value=default, height=80)
                else:
                    form_data[key] = st.text_input(label, value=default)

        st.subheader("Signature details")
        for key, label in SIGNATURE_FIELDS:
            form_data[key] = st.text_input(label, value="")

        submitted = st.form_submit_button("Generate PDF")

    if submitted:
        # keep numeric-looking totals aligned if one is blank
        if form_data.get("total_amount", "").strip() == "" and form_data.get("rental_amount", "").strip():
            form_data["total_amount"] = form_data["rental_amount"]

        pdf_bytes = build_pdf(form_data)
        st.success("PDF generated successfully.")
        st.download_button(
            label="Download PDF",
            data=pdf_bytes,
            file_name=f"ISA_{form_data.get('ihs_site_number','site').strip().replace(' ','_') or 'site'}.pdf",
            mime="application/pdf",
        )

        with st.expander("Preview captured data"):
            st.json(form_data)


if __name__ == "__main__":
    main()
