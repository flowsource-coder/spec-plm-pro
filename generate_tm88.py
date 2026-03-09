from fpdf import FPDF
import os

class TM88(FPDF):
    def draw_form(self, data):
        self.add_page()
        # Set margins
        self.set_margins(15, 15, 15)
        
        # Header
        self.set_font('helvetica', 'B', 14)
        self.cell(0, 10, "APPLICATION FOR VISA ON ARRIVAL", 0, 1, 'C')
        self.set_font('helvetica', 'B', 10)
        self.cell(0, 5, "(APPLICATION FORM TM.88)", 0, 1, 'C')
        self.ln(5)

        # Photo Box (Top Right)
        self.rect(160, 25, 35, 45)
        self.set_font('helvetica', '', 8)
        self.text(165, 45, "PHOTO 4x6 cm")
        
        self.set_y(35)
        self.set_font('helvetica', '', 10)
        
        # Form Content
        row_h = 9
        
        def labeled_field(label, value, w1=40, w2=0):
            self.set_font('helvetica', 'B', 10)
            self.cell(w1, row_h, f"{label}: ", 0, 0)
            self.set_font('helvetica', '', 10)
            self.cell(w2, row_h, str(value), 'B', 1)
            self.ln(1)

        labeled_field("Family Name", data['surname'])
        labeled_field("First Name", data['given_names'])
        labeled_field("Middle Name", "-")
        labeled_field("Nationality", data['nationality'])
        
        self.set_font('helvetica', 'B', 10)
        self.cell(40, row_h, "Passport No:", 0, 0)
        self.set_font('helvetica', '', 10)
        self.cell(50, row_h, data['passport_no'], 'B', 0)
        self.set_font('helvetica', 'B', 10)
        self.cell(25, row_h, " Issued at:", 0, 0)
        self.set_font('helvetica', '', 10)
        self.cell(0, row_h, data['pob'], 'B', 1)
        self.ln(1)

        self.set_font('helvetica', 'B', 10)
        self.cell(40, row_h, "Date of Issue:", 0, 0)
        self.set_font('helvetica', '', 10)
        self.cell(50, row_h, data['issue'], 'B', 0)
        self.set_font('helvetica', 'B', 10)
        self.cell(25, row_h, " Expiry Date:", 0, 0)
        self.set_font('helvetica', '', 10)
        self.cell(0, row_h, data['expiry'], 'B', 1)
        self.ln(1)

        labeled_field("Date of Birth", data['dob'])
        labeled_field("Place of Birth", data['pob'])
        labeled_field("Occupation", "PRIVATE") # Common default
        labeled_field("Permanent Address", "CHINA")
        labeled_field("Address in Thailand", data['address'])
        labeled_field("Flight No.", data['flight'])
        labeled_field("Purpose of Visit", data['purpose'])
        labeled_field("Duration of Stay", data['stay'])

        self.ln(10)
        self.set_font('helvetica', 'B', 10)
        self.cell(0, 10, "Signature _____________________________ Date __________________", 0, 1, 'R')
        
        self.ln(10)
        self.set_font('helvetica', 'I', 8)
        self.multi_cell(0, 5, "FOR OFFICIAL USE ONLY:\nVisa No. _______________ Date of Issue _______________ Fee 2,000 THB Paid")

def generate_3_forms():
    applicants = [
        {
            "filename": "TM88_LI_YUANFENG.pdf",
            "name": "LI YUANFENG", "surname": "LI", "given_names": "YUANFENG",
            "nationality": "CHINESE", "dob": "19/09/1984", "pob": "CHINA",
            "passport_no": "EK3205126", "issue": "23/04/2023", "expiry": "22/04/2033",
            "flight": "HO1357", "port": "BANGKOK SUVARNABHUMI", "address": "971 Ploenchit Road, Pathum Wan, Bangkok",
            "purpose": "TOURISM", "stay": "15 DAYS"
        },
        {
            "filename": "TM88_LIU_CHENGXI.pdf",
            "name": "LIU CHENGXI", "surname": "LIU", "given_names": "CHENGXI",
            "nationality": "CHINESE", "dob": "16/10/2012", "pob": "CHINA",
            "passport_no": "EK8227397", "issue": "11/10/2023", "expiry": "10/07/2028",
            "flight": "HO1357", "port": "BANGKOK SUVARNABHUMI", "address": "971 Ploenchit Road, Pathum Wan, Bangkok",
            "purpose": "TOURISM", "stay": "15 DAYS"
        },
        {
            "filename": "TM88_LIU_YUAN.pdf",
            "name": "LIU YUAN", "surname": "LIU", "given_names": "YUAN",
            "nationality": "CHINESE", "dob": "01/02/1980", "pob": "CHINA",
            "passport_no": "EJ6300943", "issue": "04/11/2022", "expiry": "03/11/2032",
            "flight": "HO1357", "port": "BANGKOK SUVARNABHUMI", "address": "971 Ploenchit Road, Pathum Wan, Bangkok",
            "purpose": "TOURISM", "stay": "15 DAYS"
        }
    ]
    
    out_dir = "/Users/terrybot/.openclaw/media/outbound"
    os.makedirs(out_dir, exist_ok=True)
    
    paths = []
    for app in applicants:
        pdf = TM88()
        pdf.draw_form(app)
        path = os.path.join(out_dir, app['filename'])
        pdf.output(path)
        paths.append(path)
    
    return paths

if __name__ == "__main__":
    generate_3_forms()
