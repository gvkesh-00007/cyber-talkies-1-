from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime
import os

class ComplaintPDFGenerator:
    
    def __init__(self, output_dir='uploads/pdfs'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def generate_complaint_pdf(self, complaint_data):
        """Generate PDF from complaint data"""
        complaint_id = complaint_data.get('complaint_id', 'DRAFT')
        filename = f"{complaint_id}.pdf"
        filepath = os.path.join(self.output_dir, filename)
        
        # Create PDF
        c = canvas.Canvas(filepath, pagesize=A4)
        width, height = A4
        
        # Header
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(width/2, height - 50, "CYBER CRIME COMPLAINT")
        
        c.setFont("Helvetica", 10)
        c.drawCentredString(width/2, height - 70, f"Complaint ID: {complaint_id}")
        c.drawCentredString(width/2, height - 85, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Line separator
        c.line(50, height - 100, width - 50, height - 100)
        
        y_position = height - 130
        
        # Personal Information Section
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, "PERSONAL INFORMATION")
        y_position -= 25
        
        c.setFont("Helvetica", 11)
        personal_info = [
            f"Name: {complaint_data.get('name', 'N/A')}",
            f"Phone Number: {complaint_data.get('phone_number', 'N/A')}",
            f"Address: {complaint_data.get('address', 'N/A')}"
        ]
        
        for info in personal_info:
            c.drawString(70, y_position, info)
            y_position -= 20
        
        y_position -= 10
        
        # Evidence Section
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, "EVIDENCE AND DESCRIPTION")
        y_position -= 25
        
        c.setFont("Helvetica", 11)
        c.drawString(70, y_position, "Description:")
        y_position -= 15
        
        # Word wrap for description
        description = complaint_data.get('detailed_description', 'N/A')
        words = description.split()
        line = ""
        for word in words:
            if len(line + word) < 80:
                line += word + " "
            else:
                c.drawString(90, y_position, line)
                y_position -= 15
                line = word + " "
        if line:
            c.drawString(90, y_position, line)
            y_position -= 20
        
        y_position -= 10
        
        transaction_info = [
            f"Number of Transactions: {complaint_data.get('num_transactions', 'N/A')}",
            f"Transaction ID (Sender): {complaint_data.get('transaction_id_sender', 'N/A')}",
            f"Transaction ID (Receiver): {complaint_data.get('transaction_id_receiver', 'N/A')}",
            f"IFSC Code: {complaint_data.get('ifsc_code', 'N/A')}",
            f"Timestamp: {complaint_data.get('timestamp', 'N/A')}"
        ]
        
        for info in transaction_info:
            c.drawString(70, y_position, info)
            y_position -= 20
        
        y_position -= 10
        
        # Suspect Information Section
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, "SUSPECT INFORMATION")
        y_position -= 25
        
        c.setFont("Helvetica", 11)
        suspect_info = [
            f"Name: {complaint_data.get('suspect_name', 'Not Provided')}",
            f"Social Media: {complaint_data.get('suspect_social_media', 'Not Provided')}",
            f"Phone: {complaint_data.get('suspect_phone', 'Not Provided')}",
            f"Email: {complaint_data.get('suspect_email', 'Not Provided')}",
            f"Bank Account: {complaint_data.get('suspect_bank_account', 'Not Provided')}",
            f"Website: {complaint_data.get('suspect_website', 'Not Provided')}"
        ]
        
        for info in suspect_info:
            c.drawString(70, y_position, info)
            y_position -= 20
        
        # Footer
        c.setFont("Helvetica-Italic", 9)
        c.drawCentredString(width/2, 50, "This is a system-generated complaint document.")
        c.drawCentredString(width/2, 35, "For verification, visit: https://cybercrime.gov.in")
        
        # Save PDF
        c.save()
        
        return filepath
