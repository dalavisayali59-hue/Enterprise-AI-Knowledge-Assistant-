import os

def create_simple_pdf(filename, title, content_lines):
    """
    Generate a valid PDF file directly without third-party external dependencies.
    """
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    def clean_text(text):
        return text.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')
    
    text_stream = f"BT\n/F1 16 Tf\n50 750 Td\n({clean_text(title)}) Tj\nET\n"
    
    y = 710
    text_stream += "BT\n/F1 11 Tf\n"
    for line in content_lines:
        text_stream += f"50 {y} Td\n({clean_text(line)}) Tj\n"
        y -= 18
    text_stream += "ET\n"
    
    stream_bytes = text_stream.encode('latin-1')
    stream_len = len(stream_bytes)
    
    header = "%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    stream_obj = f"5 0 obj\n<< /Length {stream_len} >>\nstream\n"
    footer = "\nendstream\nendobj\nxref\n0 6\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000115 00000 n \n0000000246 00000 n \n0000000318 00000 n \ntrailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n410\n%%EOF\n"
    
    full_pdf_bytes = header.encode('latin-1') + stream_obj.encode('latin-1') + stream_bytes + footer.encode('latin-1')
    
    with open(filename, "wb") as f:
        f.write(full_pdf_bytes)

def generate_all_sample_pdfs(base_dir):
    sample_dir = os.path.join(base_dir, "sample_documents")
    
    # 1. Company Policy PDF
    create_simple_pdf(
        os.path.join(sample_dir, "company_policy.pdf"),
        "Enterprise AI Corp - General Company Policy",
        [
            "1. Code of Conduct: Enterprise AI Corp expects all employees to adhere to integrity.",
            "2. Data Privacy: Confidential information must be encrypted and protected at all times.",
            "3. Information Security: Unauthorized sharing of sensitive IP or code is strictly prohibited.",
            "4. Remote Work Policy: Connect through enterprise VPN and maintain core hours 9 AM to 5 PM.",
            "5. Equal Opportunity: We foster an inclusive environment where all team members are valued."
        ]
    )
    
    # 2. Leave Policy PDF
    create_simple_pdf(
        os.path.join(sample_dir, "leave_policy.pdf"),
        "Enterprise AI Corp - HR Leave Policy 2026",
        [
            "1. Paid Time Off (PTO): Full-time employees receive 20 days of paid annual leave.",
            "2. Sick Leave: 10 days of paid sick leave annually. Medical certificate needed for >3 days.",
            "3. Parental Leave: Eligible parents receive 12 weeks of fully paid parental leave.",
            "4. Public Holidays: The company observes 11 official public holidays each year.",
            "5. Request Procedure: Submit requests through HR Portal 2 weeks in advance."
        ]
    )
    
    # 3. HR Manual PDF
    create_simple_pdf(
        os.path.join(sample_dir, "hr_manual.pdf"),
        "Enterprise AI Corp - Employee Onboarding & HR Manual",
        [
            "Welcome to Enterprise AI Corp!",
            "Section 1: Onboarding Checklist - Complete tax forms on Day 1 and setup Slack & GitHub.",
            "Section 2: Health & Benefits - Health and Dental coverage starts on 1st of following month.",
            "Section 3: Retirement - 401(k) retirement match up to 5% after 90 days of employment.",
            "Section 4: Performance Reviews - Bi-annual reviews take place in June and December."
        ]
    )

if __name__ == "__main__":
    generate_all_sample_pdfs(".")
    print("Sample PDFs generated successfully.")
