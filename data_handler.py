import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional

class SimpleDataHandler:
    """Simple handler for patient and schedule data"""
    
    def __init__(self):
        self.patients_df = self.load_patients()
        self.schedules_df = self.load_schedules()
    
    def load_patients(self) -> pd.DataFrame:
        """Load patients from CSV"""
        try:
            df = pd.read_csv('patients.csv')
            print(f"📊 Loaded {len(df)} patients")
            return df
        except Exception as e:
            print(f"❌ Error loading patients.csv: {e}")
            return pd.DataFrame()
    
    def load_schedules(self) -> pd.DataFrame:
        """Load doctor schedules from Excel"""
        try:
            df = pd.read_excel('doctor_schedules.xlsx')
            df['Date'] = pd.to_datetime(df['Date'])
            print(f"📅 Loaded {len(df)} schedule slots")
            return df
        except Exception as e:
            print(f"❌ Error loading doctor_schedules.xlsx: {e}")
            return pd.DataFrame()
    
    def find_patient(self, first_name: str, last_name: str) -> Optional[Dict]:
        """Find patient by name"""
        if self.patients_df.empty:
            return None
        
        patient = self.patients_df[
            (self.patients_df['FirstName'].str.lower() == first_name.lower()) &
            (self.patients_df['LastName'].str.lower() == last_name.lower())
        ]
        
        if not patient.empty:
            row = patient.iloc[0]
            return {
                'id': row['PatientID'],
                'name': f"{row['FirstName']} {row['LastName']}",
                'email': row['Email'],
                'phone': row['PhoneNumber'],
                'status': row['Status'],  # New or Returning
                'insurance': row['InsuranceCarrier']
            }
        return None
    
    def get_available_slots(self, doctor: str = None) -> List[Dict]:
        """Get available appointment slots"""
        if self.schedules_df.empty:
            return []
        
        available = self.schedules_df[self.schedules_df['Status'] == 'Available']
        
        if doctor:
            available = available[available['DoctorName'] == doctor]
        
        slots = []
        for _, slot in available.head(5).iterrows():  # Show only 5 slots
            slots.append({
                'doctor': slot['DoctorName'],
                'date': slot['Date'].strftime('%Y-%m-%d'),
                'time': slot['TimeSlot'].strftime('%H:%M'),
                'slot_info': f"{slot['DoctorName']} on {slot['Date'].strftime('%b %d')} at {slot['TimeSlot'].strftime('%I:%M %p')}"
            })
        
        return slots
    
    def get_doctors(self) -> List[str]:
        """Get list of available doctors"""
        if self.schedules_df.empty:
            return []
        return list(self.schedules_df['DoctorName'].unique())
    
    def book_appointment(self, patient_info: Dict, slot_info: Dict) -> Dict:
        """Simulate booking an appointment"""
        appointment = {
            'patient_name': patient_info['name'],
            'patient_email': patient_info['email'],
            'doctor': slot_info['doctor'],
            'date': slot_info['date'],
            'time': slot_info['time'],
            'duration': '30 minutes' if patient_info['status'] == 'Returning' else '60 minutes',
            'status': 'Confirmed'
        }
        
        print(f"✅ Appointment booked: {appointment['patient_name']} with {appointment['doctor']}")
        return appointment