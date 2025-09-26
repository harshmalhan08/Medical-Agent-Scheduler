
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
load_dotenv()

try:
    from langchain_groq import ChatGroq
    GROQ_AVAILABLE = True
except:
    GROQ_AVAILABLE = False

from pydantic import BaseModel, Field
from typing import Dict, Any, List
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

class AgentState(BaseModel):
    messages: List[str] = Field(default_factory=list)
    current_step: str = Field(default="greeting")
    patient_info: Dict[str, Any] = Field(default_factory=dict)
    appointment_booked: bool = Field(default=False)
    user_input: str = Field(default="")
    waiting_for_email: bool = Field(default=False)

class RealEmailHandler:
    """Real email sending using SMTP"""

    def __init__(self):
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')  # Gmail App Password
        self.email_host = os.getenv('EMAIL_HOST', 'smtp.gmail.com')
        self.email_port = int(os.getenv('EMAIL_PORT', '587'))

        self.configured = bool(self.email_address and self.email_password)

        if self.configured:
            print(f"✅ Email configured: {self.email_address}")
        else:
            print("⚠️ Email not configured")
            print("Set EMAIL_ADDRESS and EMAIL_PASSWORD in .env file")
            print("For Gmail: Use App Password, not regular password")

    def send_confirmation_email(self, appointment: Dict) -> bool:
        """Send real email confirmation"""
        if not appointment:
            print("❌ No appointment data to send email")
            return False

        if not self.configured:
            print(f"📧 [SIMULATED] Email would be sent to: {appointment.get('patient_email')}")
            print(f"   Subject: Appointment Confirmed - {appointment.get('doctor')}")
            return True

        try:
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = appointment['patient_email']
            msg['Subject'] = f"🏥 Appointment Confirmed - {appointment['doctor']}"

            # Create professional email body
            body = f"""Dear {appointment['patient_name']},

🎉 Your medical appointment has been successfully confirmed!

📋 APPOINTMENT DETAILS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
👨‍⚕️ Doctor: {appointment['doctor']}
📅 Date: {appointment['date']}
⏰ Time: {appointment['time']}
⏱️ Duration: {appointment['duration']}
🏥 Status: Confirmed

📍 CLINIC LOCATION:
Kardhani Scheme,kalwar Road-302012
Govindpura,Jaipur

⚠️ IMPORTANT REMINDERS:
• Please arrive 15 minutes early for check-in
• Bring your insurance card and photo ID
• If you need to reschedule, call us at least 24 hours in advance

💊 PREPARATION:
• Complete any intake forms sent separately
• Bring a list of current medications
• Prepare any questions for your doctor

❓ QUESTIONS OR CHANGES:
If you have questions or need to make changes, please:
• Call us at 9664369291
• Reply to this email
• Visit our website: harshmalhan.in

Thank you for choosing MediCare Health Center!
We look forward to seeing you.

Best regards,
MediCare Scheduling Team

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
This confirmation was sent on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
Appointment Reference: APT-{appointment['date'].replace('-', '')}-{appointment['time'].replace(':', '')}
"""

            msg.attach(MIMEText(body, 'plain'))

            # Send email using SMTP
            print(f"📧 Sending email to {appointment['patient_email']}...")

            with smtplib.SMTP(self.email_host, self.email_port) as server:
                server.starttls()  # Enable encryption
                server.login(self.email_address, self.email_password)
                server.send_message(msg)

            print(f"✅ Email sent successfully to {appointment['patient_email']}")
            return True

        except smtplib.SMTPAuthenticationError:
            print("❌ Email authentication failed!")
            print("Check EMAIL_ADDRESS and EMAIL_PASSWORD in .env")
            print("For Gmail: Make sure you're using an App Password, not your regular password")
            return False
        except smtplib.SMTPException as e:
            print(f"❌ SMTP error: {e}")
            return False
        except Exception as e:
            print(f"❌ Failed to send email: {e}")
            return False

    def test_email_config(self) -> bool:
        """Test email configuration"""
        if not self.configured:
            print("❌ Email not configured")
            return False

        try:
            with smtplib.SMTP(self.email_host, self.email_port) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
            print("✅ Email configuration test passed")
            return True
        except Exception as e:
            print(f"❌ Email test failed: {e}")
            return False

class SimpleMedicalAgent:
    def __init__(self):
        self.data_handler = self._create_demo_data()
        self.email_handler = RealEmailHandler()

        # Test email configuration on startup
        print("\n🔧 Testing email configuration...")
        self.email_handler.test_email_config()

    def _create_demo_data(self):
        """Create demo data for testing"""
        class DemoHandler:
            def find_patient(self, first, last):
                # Only John Smith exists in demo data
                if first.lower() == "john" and last.lower() == "smith":
                    return {
                        'name': 'John Smith',
                        'email': 'john.smith@email.com', 
                        'status': 'Returning',
                        'insurance': 'BlueCross',
                        'found': True
                    }
                # All other names are new patients
                return None

            def get_available_slots(self):
                tomorrow = datetime.now() + timedelta(days=1)
                day_after = datetime.now() + timedelta(days=2)
                return [
                    {'slot_info': f'Dr. Smith on {tomorrow.strftime("%b %d")} at 10:30 AM', 
                     'doctor': 'Dr. Smith', 'date': tomorrow.strftime('%Y-%m-%d'), 'time': '10:30'},
                    {'slot_info': f'Dr. Johnson on {day_after.strftime("%b %d")} at 2:00 PM',
                     'doctor': 'Dr. Johnson', 'date': day_after.strftime('%Y-%m-%d'), 'time': '14:00'}
                ]

        return DemoHandler()

    def process_message(self, user_message: str, state: AgentState) -> AgentState:
        """Process message with REAL email sending"""
        state.user_input = user_message

        print(f"🔄 Step: {state.current_step}, Waiting for email: {state.waiting_for_email}")

        if state.current_step == "greeting":
            response = "Hello! I'm your medical scheduling assistant. Please provide your full name."
            state.current_step = "collect_patient_info"

        elif state.current_step == "collect_patient_info":
            if state.waiting_for_email:
                # User is providing email address
                if "@" in user_message and "." in user_message:
                    state.patient_info['email'] = user_message.strip()
                    state.waiting_for_email = False

                    # Show available appointments
                    slots = self.data_handler.get_available_slots()
                    response = f"✅ Thank you! As a new patient, your appointment will be 60 minutes.\n\n📅 Available appointments:\n"
                    for i, slot in enumerate(slots, 1):
                        response += f"{i}. {slot['slot_info']}\n"
                    response += "\nWhich appointment would you like? (Enter 1 or 2)"
                    state.current_step = "book_appointment"
                else:
                    response = "Please provide a valid email address (e.g., name@email.com)"
            else:
                # User is providing name
                words = user_message.strip().split()
                if len(words) >= 2:
                    first_name, last_name = words[0], words[1]
                    patient = self.data_handler.find_patient(first_name, last_name)

                    if patient:
                        # EXISTING PATIENT FOUND
                        state.patient_info = patient
                        slots = self.data_handler.get_available_slots()
                        response = f"✅ Found you! You're a returning patient (30 min appointments).\n\n📅 Available appointments:\n"
                        for i, slot in enumerate(slots, 1):
                            response += f"{i}. {slot['slot_info']}\n"
                        response += "\nWhich appointment? (Enter 1 or 2)"
                        state.current_step = "book_appointment"
                    else:
                        # NEW PATIENT - Ask for email
                        state.patient_info = {
                            'name': f"{first_name.title()} {last_name.title()}",
                            'status': 'New',
                            'found': False
                        }
                        state.waiting_for_email = True
                        response = f"Welcome {state.patient_info['name']}! I don't see you in our system, so you'll be a new patient.\n\nPlease provide your email address for appointment confirmation:"
                else:
                    response = "Please provide your first and last name."

        elif state.current_step == "book_appointment":
            try:
                choice = int(user_message.strip()) - 1
                slots = self.data_handler.get_available_slots()
                if 0 <= choice < len(slots):
                    # Create appointment
                    appointment = {
                        'patient_name': state.patient_info['name'],
                        'patient_email': state.patient_info['email'],
                        'doctor': slots[choice]['doctor'], 
                        'date': slots[choice]['date'],
                        'time': slots[choice]['time'],
                        'duration': '60 minutes' if state.patient_info['status'] == 'New' else '30 minutes'
                    }

                    # Send REAL email
                    print(f"\n📧 Attempting to send email to {appointment['patient_email']}...")
                    email_sent = self.email_handler.send_confirmation_email(appointment)

                    state.appointment_booked = True
                    response = f"✅ APPOINTMENT CONFIRMED!\n\n"
                    response += f"👤 Patient: {appointment['patient_name']} ({'New Patient' if state.patient_info['status'] == 'New' else 'Returning Patient'})\n"
                    response += f"👨‍⚕️ Doctor: {appointment['doctor']}\n"
                    response += f"📅 Date: {appointment['date']}\n"
                    response += f"⏰ Time: {appointment['time']}\n"
                    response += f"⏱️ Duration: {appointment['duration']}\n"

                    if email_sent:
                        response += f"\n📧 ✅ Confirmation email sent to: {appointment['patient_email']}"
                    else:
                        response += f"\n📧 ❌ Email failed to send (check configuration)"

                    if state.patient_info['status'] == 'New':
                        response += "\n\n📋 As a new patient, please arrive 30 minutes early to complete intake forms."

                    response += "\n\nIs there anything else I can help you with?"
                    state.current_step = "complete"
                else:
                    response = "❌ Invalid choice. Please enter 1 or 2."
            except ValueError:
                response = "❌ Please enter a number (1 or 2)."

        else:  # complete step
            response = "Thank you for using our medical scheduling system!"

        state.messages.append(response)
        return state

def create_agent():
    return SimpleMedicalAgent()

if __name__ == "__main__":
    print("🧪 Testing Medical Agent with REAL email sending...")

    # Check if email is configured
    email_configured = bool(os.getenv('EMAIL_ADDRESS') and os.getenv('EMAIL_PASSWORD'))

    if not email_configured:
        print("\n⚠️ EMAIL NOT CONFIGURED!")
        print("To enable real email sending, add to your .env file:")
        print("EMAIL_ADDRESS=your_email@gmail.com")
        print("EMAIL_PASSWORD=your_app_password")
        print("\nFor Gmail:")
        print("1. Enable 2-factor authentication")
        print("2. Generate App Password (not regular password)")
        print("3. Use the App Password in EMAIL_PASSWORD")
        print("\nEmails will be simulated until configured.\n")

    agent = create_agent()
    print("\n✅ Agent ready - emails will be sent for real if configured!")