import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import Dict

class SimpleEmailHandler:
    """Simple email handler for appointment confirmations"""

    def __init__(self):
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        self.configured = bool(self.email_address and self.email_password)

        if not self.configured:
            print("⚠️ Email not configured - will simulate sending")

    def send_confirmation_email(self, appointment: Dict) -> bool:
        """Send appointment confirmation email"""

        if not self.configured:
            # Simulate email sending for demo
            print(f"📧 [SIMULATED] Confirmation email sent to: {appointment['patient_email']}")
            print(f"Subject: Appointment Confirmed - {appointment['doctor']}")
            return True

        try:
            # Create email
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = appointment['patient_email']
            msg['Subject'] = f"Appointment Confirmed - {appointment['doctor']}"

            # Email body
            body = self._create_email_body(appointment)
            msg.attach(MIMEText(body, 'plain'))

            # Send email
            with smtplib.SMTP('smtp.gmail.com', 587) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
                server.send_message(msg)

            print(f"📧 Confirmation email sent to: {appointment['patient_email']}")
            return True

        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def _create_email_body(self, appointment: Dict) -> str:
        """Create email body for appointment confirmation"""
        return f"""Dear {appointment['patient_name']},

        Your medical appointment has been confirmed!

📅 APPOINTMENT DETAILS:
• Doctor: {appointment['doctor']}
• Date: {appointment['date']}
• Time: {appointment['time']}
• Duration: {appointment['duration']}

📍 LOCATION:
MediCare Center
456 Healthcare Blvd, Suite 300

⏰ IMPORTANT:
• Please arrive 15 minutes early
• Bring your insurance card and photo ID
• Complete any forms sent separately

Questions? Call us at (555) 123-4567

Best regards,
MediCare Scheduling Team

---
Appointment booked on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
"""
