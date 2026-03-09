from fpdf import FPDF
import os

class VOAForm(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(0, 10, 'APPLICATION FOR VISA ON ARRIVAL (TM.88)', 0, 1, 'C')
        self.ln(5)

    def create_form(self, data):
        self.add_page()
        self.set_font('helvetica', 'B', 12)
        self.cell(0, 10, f"Applicant: {data['name']}", 0, 1, 'L')
        self.set_font('helvetica', '', 11)
        self.ln(2)
        
        fields = [
            ("Family Name", data['surname']),
            ("First Name", data['given_names']),
            ("Nationality", data['nationality']),
            ("Passport No.", data['passport_no']),
            ("Date of Birth", data['dob']),
            ("Place of Birth", data['pob']),
            ("Date of Issue", data['issue']),
            ("Expiry Date", data['expiry']),
            ("Flight No.", data['flight']),
            ("Port of Arrival", data['port']),
            ("Address in Thailand", data['address']),
            ("Purpose of Visit", data['purpose']),
            ("Length of Stay", data['stay'])
        ]
        
        for label, value in fields:
            self.set_font('helvetica', 'B', 10)
            self.cell(45, 8, f"{label}:", 1, 0)
            self.set_font('helvetica', '', 10)
            self.cell(0, 8, f" {value}", 1, 1)
        
        self.ln(10)
        self.set_font('helvetica', 'I', 9)
        self.multi_cell(0, 5, "Note: This is a prepared data sheet for Thailand Visa on Arrival. Please transcribe these details onto the official TM.88 form provided at the airport.")

def generate_voa_docs():
    pdf = VOAForm()
    
    # Checklist Page
    pdf.add_page()
    pdf.set_font('helvetica', 'B', 16)
    pdf.cell(0, 15, "Thailand Visa on Arrival Checklist", 0, 1, 'C')
    pdf.set_font('helvetica', '', 12)
    items = [
        "1. Passport (valid for at least 30 days)",
        "2. Completed TM.88 Application Form (Use the attached data sheets)",
        "3. One Photo (4x6 cm) - (Provided in previous message)",
        "4. Confirmed Return Flight Ticket (within 15 days)",
        "5. Proof of Accommodation (Hotel booking at 971 Ploenchit Rd)",
        "6. Visa Fee: 2,000 THB in CASH (Thai Baht only)",
        "7. Proof of Funds: 10,000 THB (Individual) or 20,000 THB (Family)"
    ]
    for item in items:
        pdf.multi_cell(0, 10, item)
        pdf.ln(2)

    # Applicants Data
    applicants = [
        {
            "name": "LI YUANFENG", "surname": "LI", "given_names": "YUANFENG",
            "nationality": "CHINESE", "dob": "19/09/1984", "pob": "CHINA",
            "passport_no": "EK3205126", "issue": "23/04/2023", "expiry": "22/04/2033",
            "flight": "HO1357", "port": "BANGKOK SUVARNABHUMI", "address": "971 Ploenchit Road, Bangkok",
            "purpose": "TOURISM", "stay": "15 DAYS"
        },
        {
            "name": "LIU CHENGXI", "surname": "LIU", "given_names": "CHENGXI",
            "nationality": "CHINESE", "dob": "16/10/2012", "pob": "CHINA",
            "passport_no": "EK8227397", "issue": "11/10/2023", "expiry": "10/07/2028",
            "flight": "HO1357", "port": "BANGKOK SUVARNABHUMI", "address": "971 Ploenchit Road, Bangkok",
            "purpose": "TOURISM", "stay": "15 DAYS"
        },
        {
            "name": "LIU YUAN", "surname": "LIU", "given_names": "YUAN",
            "nationality": "CHINESE", "dob": "01/02/1980", "pob": "CHINA",
            "passport_no": "EJ6300943", "issue": "04/11/2022", "expiry": "03/11/2032",
            "flight": "HO1357", "port": "BANGKOK SUVARNABHUMI", "address": "971 Ploenchit Road, Bangkok",
            "purpose": "TOURISM", "stay": "15 DAYS"
        }
    ]
    
    for app in applicants:
        pdf.create_form(app)

    output_path = "/Users/terrybot/.openclaw/media/outbound/thailand_voa_application_data.pdf"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    pdf.output(output_path)
    print(f"Generated: {output_path}")

if __name__ == "__main__":
    generate_voa_docs()
