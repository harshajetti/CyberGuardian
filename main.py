import json
import random
import string
from datetime import datetime

# ---------------------------
# NLP Cybercrime Detection Class
# ---------------------------
class CybercrimeDetector:
    def __init__(self):
        self.cybercrime_keywords = {
            'Phishing': ['phishing', 'otp', 'password', 'bank', 'card', 'cvv', 'pin', 'account', 'lottery', 'prize', 'won', 'claim', 'verify', 'link', 'click'],
            'Hacking': ['hacked', 'hack', 'unauthorized', 'access', 'breach', 'compromised', 'account', 'password', 'login', 'stolen'],
            'Ransomware': ['ransomware', 'encrypted', 'decrypt', 'ransom', 'bitcoin', 'locked', 'files', 'payment', 'restore'],
            'Identity Theft': ['identity', 'stolen', 'fraud', 'impersonation', 'fake', 'profile', 'documents', 'aadhar', 'pan'],
            'Cyberbullying': ['threat', 'threatening', 'bullying', 'harassment', 'abuse', 'blackmail', 'messages', 'intimidation', 'extortion'],
            'Online Fraud': ['fraud', 'scam', 'cheating', 'fake', 'payment', 'upi', 'transaction', 'refund', 'order'],
            'Social Media Crime': ['facebook', 'instagram', 'twitter', 'whatsapp', 'social media', 'post', 'share', 'fake account'],
            'Data Breach': ['data', 'leak', 'breach', 'exposed', 'database', 'information', 'personal', 'confidential']
        }
    
    def detect(self, complaint_text):
        """Detect cybercrime types from complaint text"""
        complaint_lower = complaint_text.lower()
        detected_crimes = []
        
        for crime_type, keywords in self.cybercrime_keywords.items():
            for keyword in keywords:
                if keyword in complaint_lower:
                    if crime_type not in detected_crimes:
                        detected_crimes.append(crime_type)
                    break
        
        if not detected_crimes:
            detected_crimes.append("Unknown/Other")
        
        return detected_crimes

# ---------------------------
# Hotspot Data Generator
# ---------------------------
class HotspotGenerator:
    def __init__(self):
        self.indian_states = [
            {"name": "Maharashtra", "lat": 19.7515, "lng": 75.7139},
            {"name": "Delhi", "lat": 28.7041, "lng": 77.1025},
            {"name": "Karnataka", "lat": 15.3173, "lng": 75.7139},
            {"name": "Tamil Nadu", "lat": 11.1271, "lng": 78.6569},
            {"name": "Uttar Pradesh", "lat": 26.8467, "lng": 80.9462},
            {"name": "West Bengal", "lat": 22.9868, "lng": 87.8550},
            {"name": "Gujarat", "lat": 22.2587, "lng": 71.1924},
            {"name": "Telangana", "lat": 18.1124, "lng": 79.0193},
            {"name": "Rajasthan", "lat": 27.0238, "lng": 74.2179},
            {"name": "Kerala", "lat": 10.8505, "lng": 76.2711}
        ]
        
        self.crime_types = ['Phishing', 'Hacking', 'Ransomware', 'Identity Theft', 
                           'Cyberbullying', 'Online Fraud', 'Social Media Crime']
    
    def generate_hotspots(self):
        """Generate random hotspot data for mapping"""
        hotspots = []
        for state in self.indian_states:
            hotspot = {
                "state": state["name"],
                "lat": state["lat"],
                "lng": state["lng"],
                "crime_type": random.choice(self.crime_types),
                "count": random.randint(10, 100)
            }
            hotspots.append(hotspot)
        return hotspots

# ---------------------------
# Complaint Manager
# ---------------------------
class ComplaintManager:
    def __init__(self):
        self.complaints = []
    
    def generate_acknowledgment_number(self):
        """Generate unique acknowledgment number"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        return f"CG-{timestamp}-{random_str}"
    
    def add_complaint(self, user_name, user_email, complaint_text, detected_crimes, files_count=0):
        """Add a new complaint"""
        complaint = {
            "acknowledgment_number": self.generate_acknowledgment_number(),
            "user_name": user_name,
            "user_email": user_email,
            "complaint_text": complaint_text,
            "detected_crimes": detected_crimes,
            "files_count": files_count,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "Submitted",
            "is_new_crime": "Unknown/Other" in detected_crimes
        }
        self.complaints.append(complaint)
        return complaint
    
    def get_all_complaints(self):
        """Get all complaints"""
        return self.complaints
    
    def get_complaint_by_ack_number(self, ack_number):
        """Get complaint by acknowledgment number"""
        for complaint in self.complaints:
            if complaint["acknowledgment_number"] == ack_number:
                return complaint
        return None

# ---------------------------
# Chatbot
# ---------------------------
class CyberBot:
    def __init__(self):
        self.responses = {
            "hello": "Hello! I'm CyberBot. How can I help you with cybercrime-related queries?",
            "hi": "Hi there! I'm here to assist you with cybercrime information.",
            "phishing": "Phishing is a type of cybercrime where attackers trick you into sharing sensitive information like passwords, OTPs, or bank details through fake messages or websites.",
            "hacking": "Hacking involves unauthorized access to computer systems, accounts, or networks. Always use strong passwords and enable two-factor authentication.",
            "ransomware": "Ransomware is malicious software that encrypts your files and demands payment for decryption. Never pay the ransom and report it immediately.",
            "identity theft": "Identity Theft occurs when someone steals your personal information to impersonate you or commit fraud. Protect your Aadhar, PAN, and other documents.",
            "cyberbullying": "Cyberbullying includes harassment, threats, or intimidation online. Report such incidents and block the offender immediately.",
            "fraud": "Online fraud involves deceptive practices to steal money or information. Verify sources before making payments or sharing details.",
            "help": "You can ask me about different types of cybercrimes like Phishing, Hacking, Ransomware, Identity Theft, Cyberbullying, and more!",
            "thank": "You're welcome! Stay safe online!",
            "bye": "Goodbye! Stay vigilant against cybercrimes!"
        }
    
    def get_response(self, user_message):
        """Get chatbot response based on user message"""
        message_lower = user_message.lower()
        
        # Check for specific keywords
        for keyword, response in self.responses.items():
            if keyword in message_lower:
                return response
        
        # Default response
        return "I'm here to help with cybercrime information. You can ask me about Phishing, Hacking, Ransomware, Identity Theft, Cyberbullying, or Online Fraud."

# ---------------------------
# Initialize Components
# ---------------------------
def initialize_app():
    """Initialize all application components"""
    detector = CybercrimeDetector()
    hotspot_gen = HotspotGenerator()
    complaint_mgr = ComplaintManager()
    chatbot = CyberBot()
    
    print("✅ CyberGuardian AI Initialized Successfully!")
    print("✅ Cybercrime Detector Ready")
    print("✅ Hotspot Generator Ready")
    print("✅ Complaint Manager Ready")
    print("✅ CyberBot Ready")
    
    return detector, hotspot_gen, complaint_mgr, chatbot

if __name__ == "__main__":
    from app import app
    
    # Initialize components
    detector, hotspot_gen, complaint_mgr, chatbot = initialize_app()
    
    # Store in app config
    app.config['DETECTOR'] = detector
    app.config['HOTSPOT_GEN'] = hotspot_gen
    app.config['COMPLAINT_MGR'] = complaint_mgr
    app.config['CHATBOT'] = chatbot
    
    # Run Flask app
    print("\n" + "="*50)
    print("🚀 Starting CyberGuardian AI Portal")
    print("="*50 + "\n")
    app.run(host="0.0.0.0", port=7860, debug=True)