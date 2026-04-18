from flask import Flask, render_template, request, jsonify, send_file
import os
import random
from datetime import datetime
import joblib
import warnings
import speech_recognition as sr
import pyttsx3
import io
import wave
import struct
import numpy as np

# Try to import pydub for audio format conversion
try:
    from pydub import AudioSegment
    PYDUB_AVAILABLE = True
except ImportError:
    PYDUB_AVAILABLE = False
    print("[WARNING] pydub not available - audio format conversion will use fallback method")

# Try to import hotspot manager
try:
    from update_hotspots import HotspotManager
    HOTSPOT_AVAILABLE = True
except ImportError:
    HOTSPOT_AVAILABLE = False
    HotspotManager = None
    print("[WARNING] Hotspot manager not available - complaint logging disabled")

# Try to import city hotspot tracker
try:
    from city_hotspot_tracker import CityHotspotTracker
    CITY_TRACKER_AVAILABLE = True
except ImportError:
    CITY_TRACKER_AVAILABLE = False
    CityHotspotTracker = None
    print("[WARNING] City hotspot tracker not available - location tracking disabled")

warnings.filterwarnings('ignore')

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 25 * 1024 * 1024  # 25MB max file size for audio


# ============================================================
# VOICE HANDLER CLASS
# ============================================================
class VoiceHandler:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.tts_engine = pyttsx3.init()
        # Configure TTS voice
        voices = self.tts_engine.getProperty('voices')
        # Try to use a female voice if available
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                self.tts_engine.setProperty('voice', voice.id)
                break
        self.tts_engine.setProperty('rate', 180)  # Slightly slower for clarity

    def _convert_webm_to_wav(self, audio_data):
        """Convert browser WebM/MP4 audio to proper WAV format using pydub"""
        if not PYDUB_AVAILABLE:
            return None
            
        try:
            # Try WebM format (most common from MediaRecorder)
            try:
                audio = AudioSegment.from_file(io.BytesIO(audio_data), format="webm")
            except:
                # Try MP4 format
                try:
                    audio = AudioSegment.from_file(io.BytesIO(audio_data), format="mp4")
                except:
                    # Try OGG format
                    try:
                        audio = AudioSegment.from_file(io.BytesIO(audio_data), format="ogg")
                    except:
                        return None
            
            # Ensure mono, 16-bit, 16000 Hz (optimal for Google Speech API)
            audio = audio.set_channels(1)
            audio = audio.set_frame_rate(16000)
            audio = audio.set_sample_width(2)
            
            # Export to WAV
            wav_buffer = io.BytesIO()
            audio.export(wav_buffer, format="wav")
            wav_buffer.seek(0)
            return wav_buffer
        except Exception as e:
            print(f"[DEBUG] pydub conversion failed: {e}")
            return None

    def _raw_pcm_to_wav(self, audio_data):
        """Fallback: wrap raw PCM data in WAV container"""
        try:
            sample_rate = 16000
            num_channels = 1
            sample_width = 2
            
            wav_buffer = io.BytesIO()
            with wave.open(wav_buffer, 'wb') as wav_file:
                wav_file.setnchannels(num_channels)
                wav_file.setsampwidth(sample_width)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(audio_data)
            
            wav_buffer.seek(0)
            return wav_buffer
        except:
            return None

    def speech_to_text(self, audio_data):
        """Convert audio data to text with intelligent format detection"""
        try:
            if not audio_data or len(audio_data) == 0:
                return "No audio data received"
            
            print(f"[DEBUG] Received audio data: {len(audio_data)} bytes")
            
            # Method 1: Try direct processing (if already WAV)
            try:
                audio_file = io.BytesIO(audio_data)
                audio_file.seek(0)
                with sr.AudioFile(audio_file) as source:
                    audio = self.recognizer.record(source)
                    text = self.recognizer.recognize_google(audio)
                    print(f"[DEBUG] Direct recognition succeeded: {text}")
                    return text.strip()
            except Exception as e1:
                print(f"[DEBUG] Direct processing failed: {e1}")
            
            # Method 2: Try pydub conversion (WebM/MP4 → WAV)
            wav_buffer = self._convert_webm_to_wav(audio_data)
            if wav_buffer:
                try:
                    with sr.AudioFile(wav_buffer) as source:
                        audio = self.recognizer.record(source)
                        text = self.recognizer.recognize_google(audio)
                        print(f"[DEBUG] pydub conversion succeeded: {text}")
                        return text.strip()
                except sr.UnknownValueError:
                    print("[DEBUG] pydub conversion worked but audio not understood")
                    return "Could not understand the audio. Please speak clearly and try again."
                except sr.RequestError as e:
                    print(f"[DEBUG] Google API error: {e}")
                    return f"Speech service error: {e}"
                except Exception as e:
                    print(f"[DEBUG] pydub method failed: {e}")
            
            # Method 3: Try raw PCM wrapping (fallback)
            wav_buffer = self._raw_pcm_to_wav(audio_data)
            if wav_buffer:
                try:
                    with sr.AudioFile(wav_buffer) as source:
                        audio = self.recognizer.record(source)
                        text = self.recognizer.recognize_google(audio)
                        print(f"[DEBUG] Raw PCM conversion succeeded: {text}")
                        return text.strip()
                except Exception as e:
                    print(f"[DEBUG] Raw PCM fallback failed: {e}")
            
            return "Could not process audio. Please ensure microphone is working and try again."
                    
        except sr.UnknownValueError:
            return "Could not understand the audio. Please speak clearly and try again."
        except sr.RequestError as e:
            return f"Speech service error: {e}"
        except Exception as e:
            print(f"[DEBUG] Unexpected error: {e}")
            return f"Error processing audio: {e}"

    def text_to_speech(self, text):
        """Convert text to speech and return audio data"""
        try:
            # Create a temporary file for the audio
            temp_file = "temp_speech.wav"
            self.tts_engine.save_to_file(text, temp_file)
            self.tts_engine.runAndWait()

            # Read the file and return as bytes
            with open(temp_file, 'rb') as f:
                audio_data = f.read()

            # Clean up temp file
            if os.path.exists(temp_file):
                os.remove(temp_file)

            return audio_data
        except Exception as e:
            print(f"TTS Error: {e}")
            return None

    def announce_crime_detection(self, crime_type):
        """Generate voice announcement for detected crime"""
        messages = {
            "Phishing": "Alert! The cyber crime you're facing is Phishing. Someone is trying to steal your personal information through fake links or messages. Do not click suspicious links or share your OTP with anyone.",
            "Hacking": "Alert! The cyber crime you're facing is Hacking. Your account has been compromised. Change your password immediately and enable two-factor authentication.",
            "Ransomware": "Alert! The cyber crime you're facing is Ransomware. Your files have been encrypted. Do not pay any ransom. Contact cybercrime authorities immediately.",
            "Identity Theft": "Alert! The cyber crime you're facing is Identity Theft. Your personal information has been stolen. Freeze your credit and file a police complaint immediately.",
            "Cyberbullying": "Alert! The cyber crime you're facing is Cyberbullying. You are being harassed online. Block the person, save evidence, and report to the platform.",
            "Online Fraud": "Alert! The cyber crime you're facing is Online Fraud. You have been scammed. Contact your bank immediately and file a police complaint.",
            "Unknown": "We could not determine the specific type of cyber crime from your complaint. Please provide more details or contact cybercrime authorities directly."
        }

        message = messages.get(crime_type, f"Alert! Detected cyber crime type: {crime_type}")
        return self.text_to_speech(message)


# ============================================================
# 1) CYBERCRIME DETECTOR (ML-BASED - Naive Bayes)
# ============================================================


# ============================================================
# 1) CYBERCRIME DETECTOR (ML-BASED - Naive Bayes)
# ============================================================
class CyberCrimeDetector:
    def __init__(self):
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load trained ML model"""
        try:
            if os.path.exists('crime_detection_model.pkl'):
                self.model = joblib.load('crime_detection_model.pkl')
                print("[ML] Cybercrime Detection Model loaded!")
            else:
                print("[WARNING] Model file not found!")
                self.model = None
        except Exception as e:
            print(f"[ERROR] {e}")
            self.model = None
    
    def detect(self, complaint_text: str):
        """Detect crime type using ML"""
        if self.model:
            try:
                return [self.model.predict([complaint_text])[0]]
            except:
                return self._fallback(complaint_text)
        return self._fallback(complaint_text)
    
    def _fallback(self, text: str):
        """Fallback keyword detection"""
        keywords = {
            "Phishing": ["otp", "link", "kyc", "bank", "verify"],
            "Hacking": ["hacked", "unauthorized", "password", "login"],
            "Ransomware": ["ransom", "encrypted", "bitcoin", "locked"],
            "Identity Theft": ["aadhar", "pan", "documents", "identity"],
            "Cyberbullying": ["bully", "threat", "abuse", "harass"],
            "Online Fraud": ["fraud", "scam", "money", "transaction"]
        }
        text_lower = text.lower()
        for crime, kws in keywords.items():
            if any(kw in text_lower for kw in kws):
                return [crime]
        return ["Unknown"]


# ============================================================
# 2) CHATBOT (ML-BASED - Naive Bayes Intent Classification)
# ============================================================
class CyberBot:
    def __init__(self):
        self.model = None
        self.responses = {}
        self.load_model()
        self._setup_responses()
    
    def load_model(self):
        """Load trained intent model"""
        try:
            if os.path.exists('chatbot_intent_model.pkl'):
                self.model = joblib.load('chatbot_intent_model.pkl')
                print("[ML] Chatbot Intent Model loaded!")
            else:
                print("[WARNING] Chatbot model not found!")
                self.model = None
        except Exception as e:
            print(f"[ERROR] {e}")
            self.model = None
    
    def _setup_responses(self):
        """Setup intent responses"""
        self.responses = {
            "phishing_info": "Phishing is when attackers send fake messages to steal passwords or OTP. Always verify links before clicking!",
            "phishing_warning": "Be careful! This sounds like a phishing attempt. Never click unknown links or share your OTP/password.",
            "phishing_help": "If you clicked a phishing link: 1)Change password 2)Enable 2FA 3)Monitor account 4)Report to your bank",
            
            "hacking_info": "Hacking is unauthorized account access. Protect yourself with strong passwords and 2FA.",
            "hacking_question": "Signs of hacking: unknown login locations, missing items, unusual activity, changed settings.",
            "hacking_help": "If hacked: 1)Change password 2)Enable 2FA 3)Check activity 4)Contact support 5)File complaint",
            "hacking_warning": "Your account may be hacked! Change your password immediately and enable 2FA.",
            
            "ransomware_info": "Ransomware locks your files and demands payment. DO NOT PAY! Always backup important data.",
            "ransomware_warning": "RANSOMWARE DETECTED! Disconnect from internet and contact police cybercrime cell!",
            "ransomware_help": "If infected: 1)Disconnect 2)Do not pay 3)Contact police 4)Use recovery tools 5)Restore from backup",
            
            "identity_info": "Identity theft means someone misuses your personal data. Protect your documents and information.",
            "identity_warning": "Identity theft alert! Freeze your credit and file an FIR with police immediately.",
            "identity_help": "If stolen: 1)File FIR 2)Freeze credit 3)Monitor accounts 4)Contact banks 5)Protect documents",
            
            "cyberbullying_info": "Cyberbullying is online harassment or abuse. It is illegal and harmful.",
            "cyberbullying_warning": "Cyberbullying detected! Block this person and report to the platform.",
            "cyberbullying_help": "Combat cyberbullying: 1)Block user 2)Save evidence 3)Report 4)Tell trusted adults 5)Do not engage",
            
            "fraud_info": "Online fraud involves scams and deception. Use trusted platforms and verify before paying.",
            "fraud_warning": "Possible scam! Do not send money. Report to platform and police immediately.",
            "fraud_help": "If scammed: 1)Contact bank 2)File police complaint 3)Report to cybercrime 4)Monitor accounts",
            
            "general": "I am CyberBot! Ask me about phishing, hacking, ransomware, identity theft, cyberbullying, or fraud."
        }
    
    def get_response(self, message: str):
        """Get response using ML or fallback"""
        if self.model:
            try:
                intent = self.model.predict([message])[0]
                return self.responses.get(intent, self.responses["general"])
            except:
                return self._fallback_response(message)
        return self._fallback_response(message)
    
    def _fallback_response(self, msg: str):
        """Fallback rule-based response"""
        msg_lower = msg.lower()
        if any(w in msg_lower for w in ["otp", "link", "phishing", "kyc"]):
            return self.responses["phishing_warning"]
        elif any(w in msg_lower for w in ["hack", "password", "login"]):
            return self.responses["hacking_help"]
        elif any(w in msg_lower for w in ["ransom", "encrypted", "bitcoin"]):
            return self.responses["ransomware_warning"]
        elif any(w in msg_lower for w in ["aadhar", "pan", "identity"]):
            return self.responses["identity_warning"]
        elif any(w in msg_lower for w in ["bully", "threat", "harass"]):
            return self.responses["cyberbullying_warning"]
        elif any(w in msg_lower for w in ["fraud", "scam", "money"]):
            return self.responses["fraud_warning"]
        return self.responses["general"]


# ============================================================
# 3) HOTSPOT GENERATOR
# ============================================================
class HotspotGenerator:
    def generate_hotspots(self):
        return [
            {"city": "Hyderabad", "state": "Telangana", "lat": 17.3850, "lng": 78.4867,
             "crime_type": "Phishing", "count": 45, "risk_level": "HIGH", "last_updated": "Just now"},
            {"city": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lng": 77.5946,
             "crime_type": "Online Fraud", "count": 38, "risk_level": "HIGH", "last_updated": "Just now"},
            {"city": "Mumbai", "state": "Maharashtra", "lat": 19.0760, "lng": 72.8777,
             "crime_type": "Hacking", "count": 28, "risk_level": "MEDIUM", "last_updated": "Just now"},
            {"city": "Delhi", "state": "Delhi", "lat": 28.6139, "lng": 77.2090,
             "crime_type": "Cyberbullying", "count": 22, "risk_level": "MEDIUM", "last_updated": "Just now"},
            {"city": "Chennai", "state": "Tamil Nadu", "lat": 13.0827, "lng": 80.2707,
             "crime_type": "Identity Theft", "count": 15, "risk_level": "LOW", "last_updated": "Just now"},
        ]


# ============================================================
# 4) COMPLAINT MANAGER
# ============================================================
class ComplaintManager:
    def __init__(self):
        self.complaints = []

    def _generate_ack(self):
        return "CG" + str(random.randint(100000, 999999))

    def add_complaint(self, user_name, user_email, complaint_text, detected_crimes, files_count):
        ack = self._generate_ack()
        timestamp = datetime.now().strftime("%Y-%m-%d %I:%M %p")
        is_new_crime = "Unknown" in detected_crimes

        complaint = {
            "acknowledgment_number": ack,
            "user_name": user_name,
            "user_email": user_email,
            "complaint_text": complaint_text,
            "detected_crimes": detected_crimes,
            "files_count": files_count,
            "timestamp": timestamp,
            "is_new_crime": is_new_crime,
            "status": "Submitted"
        }

        self.complaints.append(complaint)
        return complaint

    def get_all_complaints(self):
        return self.complaints

    def get_complaint_by_ack_number(self, ack_number):
        for c in self.complaints:
            if c["acknowledgment_number"] == ack_number:
                return c
        return None


# ============================================================
# 5) INITIALIZE SYSTEM
# ============================================================
print("\n" + "="*60)
print("INITIALIZING CYBERGUARDIAN AI v2.0 (ML-BASED + VOICE)")
print("="*60)
app.config["DETECTOR"] = CyberCrimeDetector()
app.config["CHATBOT"] = CyberBot()
app.config["HOTSPOT_GEN"] = HotspotGenerator()
app.config["COMPLAINT_MGR"] = ComplaintManager()
app.config["VOICE_HANDLER"] = VoiceHandler()

# Initialize hotspot manager for updates
if HOTSPOT_AVAILABLE:
    app.config["HOTSPOT_MGR"] = HotspotManager()
    print("✓ Hotspot Manager initialized for complaint logging")
else:
    app.config["HOTSPOT_MGR"] = None

# Initialize city hotspot tracker
if CITY_TRACKER_AVAILABLE:
    app.config["CITY_TRACKER"] = CityHotspotTracker()
    print("✓ City Hotspot Tracker initialized for location tracking")
else:
    app.config["CITY_TRACKER"] = None
    
print("="*60 + "\n")


# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/submit-complaint", methods=["POST"])
def submit_complaint():
    try:
        data = request.get_json()
        user_name = data.get("user_name", "")
        user_email = data.get("user_email", "")
        complaint_text = data.get("complaint_text", "")
        files_count = data.get("files_count", 0)

        if not complaint_text:
            return jsonify({"error": "Complaint text required"}), 400

        detector = app.config.get('DETECTOR')
        complaint_mgr = app.config.get('COMPLAINT_MGR')

        detected_crimes = detector.detect(complaint_text)
        complaint = complaint_mgr.add_complaint(user_name, user_email, complaint_text, detected_crimes, files_count)

        return jsonify({
            "success": True,
            "acknowledgment_number": complaint["acknowledgment_number"],
            "detected_crimes": detected_crimes,
            "is_new_crime": complaint["is_new_crime"],
            "timestamp": complaint["timestamp"]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/detect-cybercrime", methods=["POST"])
def detect_cybercrime():
    try:
        data = request.get_json()
        complaint_text = data.get("complaint_text", "")

        if not complaint_text:
            return jsonify({"error": "Complaint text required"}), 400

        detector = app.config.get('DETECTOR')
        detected_crimes = detector.detect(complaint_text)

        return jsonify({"success": True, "detected_crimes": detected_crimes})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/get-hotspots", methods=["GET"])
def get_hotspots():
    try:
        hotspot_gen = app.config.get('HOTSPOT_GEN')
        hotspots = hotspot_gen.generate_hotspots()
        return jsonify({"success": True, "hotspots": hotspots})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/chatbot", methods=["POST"])
def chatbot():
    try:
        data = request.get_json()
        user_message = data.get("message", "")

        if not user_message:
            return jsonify({"error": "Message required"}), 400

        chatbot_instance = app.config.get('CHATBOT')
        response = chatbot_instance.get_response(user_message)

        return jsonify({"success": True, "response": response})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/get-complaints", methods=["GET"])
def get_complaints():
    try:
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        complaints = complaint_mgr.get_all_complaints()
        return jsonify({"success": True, "complaints": complaints, "total_count": len(complaints)})
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/track-complaint/<ack_number>", methods=["GET"])
def track_complaint(ack_number):
    try:
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        complaint = complaint_mgr.get_complaint_by_ack_number(ack_number)

        if not complaint:
            return jsonify({"error": "Complaint not found"}), 404

        return jsonify({"success": True, "complaint": complaint})

    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "CyberGuardian AI",
        "version": "2.0 (ML-Based - Naive Bayes)"
    }), 200

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Not found"}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Server error"}), 500

from flask import Flask, render_template, request, jsonify
import os
import random
from datetime import datetime
import re
import joblib
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Try to import TensorFlow - may not be needed if joblib is sufficient
try:
    from tensorflow.keras.models import load_model
    from tensorflow.keras.preprocessing.text import Tokenizer
    from tensorflow.keras.preprocessing.sequence import pad_sequences
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size


# ============================================================
# 1) CYBERCRIME DETECTOR (ML-BASED using Naive Bayes)
# ============================================================
class CyberCrimeDetector:
    def __init__(self):
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load the trained ML model"""
        try:
            model_path = 'crime_detection_model.pkl'
            if os.path.exists(model_path):
                self.model = joblib.load(model_path)
                print("✓ Cybercrime Detection Model loaded successfully!")
            else:
                print("⚠ Warning: Model file not found! Using fallback keyword-based detection.")
                self.model = None
                self._use_fallback = True
        except Exception as e:
            print(f"⚠ Error loading model: {e}. Using fallback detection.")
            self.model = None
            self._use_fallback = True
    
    def detect(self, complaint_text: str):
        """Detect cybercrime type using ML model or fallback"""
        if self.model is not None:
            try:
                # Use trained ML model for prediction
                prediction = self.model.predict([complaint_text])[0]
                confidence = max(self.model.predict_proba([complaint_text])[0])
                
                # Return the predicted crime type
                return [prediction]
            except Exception as e:
                print(f"Error in ML prediction: {e}")
                return self._fallback_detect(complaint_text)
        else:
            # Fallback to keyword-based detection if model unavailable
            return self._fallback_detect(complaint_text)
    
    def _fallback_detect(self, complaint_text: str):
        """Fallback keyword-based detection"""
        crime_keywords = {
            "Phishing": [
                "otp", "one time password", "verification code", "click link", "kyc", 
                "account blocked", "bank link", "fake link", "upi link", "confirm account"
            ],
            "Hacking": [
                "hacked", "unauthorized login", "unknown device", "password changed",
                "someone logged in", "account hacked", "login alert"
            ],
            "Ransomware": [
                "ransom", "files locked", "encrypted", "bitcoin", "decryption key"
            ],
            "Identity Theft": [
                "aadhar", "aadhaar", "pan", "passport", "id proof", "documents stolen"
            ],
            "Cyberbullying": [
                "bully", "harassment", "threat", "abuse", "blackmail", "morphed"
            ],
            "Online Fraud": [
                "fraud", "scam", "money debited", "transaction failed", "loan app"
            ]
        }
        
        text = complaint_text.lower().strip()
        detected = []
        
        for crime, keywords in crime_keywords.items():
            for kw in keywords:
                if kw in text:
                    detected.append(crime)
                    break
        
        return detected if detected else ["Unknown"]


# ============================================================
# 2) CHATBOT (ML-BASED using LSTM Neural Network)
# ============================================================
class CyberBot:
    def __init__(self):
        self.model = None
        self.label_encoder = None
        self.tokenizer = None
        self.intent_responses = {}
        self.load_model()
        self._setup_responses()
    
    def load_model(self):
        """Load the trained LSTM model"""
        try:
            model_path = 'chatbot_lstm_model.h5'
            encoder_path = 'chatbot_label_encoder.pkl'
            tokenizer_path = 'chatbot_tokenizer.pkl'
            
            if os.path.exists(model_path) and os.path.exists(encoder_path) and os.path.exists(tokenizer_path):
                if TF_AVAILABLE:
                    self.model = load_model(model_path)
                    self.label_encoder = joblib.load(encoder_path)
                    self.tokenizer = joblib.load(tokenizer_path)
                    print("✓ Chatbot LSTM Model loaded successfully!")
                else:
                    print("⚠ TensorFlow not available. Using fallback chatbot.")
                    self.model = None
            else:
                print("⚠ Warning: Chatbot model files not found! Using fallback responses.")
                self.model = None
        except Exception as e:
            print(f"⚠ Error loading chatbot model: {e}. Using fallback responses.")
            self.model = None
    
    def _setup_responses(self):
        """Setup intent-based responses"""
        self.intent_responses = {
            "phishing_info": "Phishing is when someone sends fake messages or links to steal your passwords, OTP, or bank details. Be careful with suspicious links! 🔒",
            "phishing_warning": "⚠️ Be careful! That sounds like a phishing attempt. Never click unknown links or share your OTP/password with anyone!",
            "phishing_help": "If you clicked a phishing link: 1) Change your password immediately, 2) Enable 2FA, 3) Monitor your account, 4) Report it to the bank/platform",
            
            "hacking_info": "Hacking is when someone gains unauthorized access to your account. They can steal data or misuse your identity. Keep strong passwords! 🔐",
            "hacking_warning": "⚠️ That sounds concerning! If your account is hacked, change password immediately and enable two-factor authentication.",
            "hacking_help": "Steps if your account is hacked: 1) Change password, 2) Enable 2FA/MFA, 3) Check account activity, 4) Contact support, 5) File complaint",
            "hacking_question": "Signs of hacking: Unknown login locations, missing items, unusual activity, changed settings. Check account activity logs!",
            
            "ransomware_info": "Ransomware locks your files and demands payment. DON'T PAY! Backup important data regularly. 💾",
            "ransomware_warning": "⚠️ RANSOMWARE ALERT! Don't pay the ransom. Disconnect from internet, backup data, and contact cybercrime authorities!",
            "ransomware_help": "If infected: 1) Disconnect from network, 2) Don't pay ransom, 3) Contact police cybercrime cell, 4) Use recovery tools, 5) Restore from backup",
            
            "identity_info": "Identity theft is when someone uses your personal info (Aadhar, PAN, photos) fraudulently. Protect your documents! 🆔",
            "identity_warning": "⚠️ Identity theft! Freeze your credit, monitor accounts, and file an FIR with police immediately.",
            "identity_help": "If identity stolen: 1) File FIR, 2) Freeze credit, 3) Monitor financial accounts, 4) Contact banks, 5) Keep documents safe",
            
            "cyberbullying_info": "Cyberbullying is online harassment, threats, or abuse. It's illegal and harmful. Block bullies and report! 🚫",
            "cyberbullying_warning": "⚠️ That's cyberbullying! Block this person, document evidence, and report to platform. Tell trusted adults!",
            "cyberbullying_help": "Combat cyberbullying: 1) Block user, 2) Save evidence, 3) Report to platform, 4) Tell parents/police, 5) Don't engage with bullies",
            
            "fraud_info": "Online fraud is when you're scammed in transactions. Use trusted platforms only. Verify before paying! 💳",
            "fraud_warning": "⚠️ That sounds like a scam! Don't send money. Report to platform and police cybercrime cell immediately.",
            "fraud_help": "If you were defrauded: 1) Contact your bank, 2) File police complaint, 3) Report to cybercrime portal, 4) Monitor accounts, 5) Get complaint number",
            
            "general": "I'm CyberBot! Ask me about phishing, hacking, ransomware, identity theft, cyberbullying, or online fraud. How can I help? 🛡️"
        }
    
    def get_response(self, user_message: str):
        """Get chatbot response using ML or rule-based approach"""
        if self.model is not None and TF_AVAILABLE:
            try:
                # Use LSTM model to predict intent
                sequence = self.tokenizer.texts_to_sequences([user_message])[0]
                padded = pad_sequences([sequence], maxlen=20, padding='post')
                prediction_idx = np.argmax(self.model.predict(padded, verbose=0))
                intent = self.label_encoder.inverse_transform([prediction_idx])[0]
                
                # Return response for the predicted intent
                return self.intent_responses.get(intent, self.intent_responses["general"])
            except Exception as e:
                print(f"Error in LSTM prediction: {e}")
                return self._fallback_response(user_message)
        else:
            return self._fallback_response(user_message)
    
    def _fallback_response(self, user_message: str):
        """Fallback rule-based response"""
        msg = user_message.lower()
        
        if any(word in msg for word in ["otp", "link", "phishing", "kyc", "bank link"]):
            return self.intent_responses["phishing_warning"]
        elif any(word in msg for word in ["hack", "password", "unknown device", "unauthorized"]):
            return self.intent_responses["hacking_help"]
        elif any(word in msg for word in ["ransom", "files locked", "encrypted", "bitcoin"]):
            return self.intent_responses["ransomware_warning"]
        elif any(word in msg for word in ["aadhar", "pan", "identity", "documents"]):
            return self.intent_responses["identity_warning"]
        elif any(word in msg for word in ["bully", "harass", "threat", "abuse"]):
            return self.intent_responses["cyberbullying_warning"]
        elif any(word in msg for word in ["fraud", "scam", "money", "transaction"]):
            return self.intent_responses["fraud_warning"]
        
        return self.intent_responses["general"]


# ============================================================
# 3) HOTSPOT GENERATOR (Top Indian Cities for Map)
# ============================================================
class HotspotGenerator:
    def generate_hotspots(self):
        return [
            {"city": "Hyderabad", "state": "Telangana", "lat": 17.3850, "lng": 78.4867,
             "crime_type": "Phishing", "count": 45, "risk_level": "HIGH", "last_updated": "Just now"},
            {"city": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lng": 77.5946,
             "crime_type": "Online Fraud", "count": 38, "risk_level": "HIGH", "last_updated": "Just now"},
            {"city": "Mumbai", "state": "Maharashtra", "lat": 19.0760, "lng": 72.8777,
             "crime_type": "Hacking", "count": 28, "risk_level": "MEDIUM", "last_updated": "Just now"},
            {"city": "Delhi", "state": "Delhi", "lat": 28.6139, "lng": 77.2090,
             "crime_type": "Cyberbullying", "count": 22, "risk_level": "MEDIUM", "last_updated": "Just now"},
            {"city": "Chennai", "state": "Tamil Nadu", "lat": 13.0827, "lng": 80.2707,
             "crime_type": "Identity Theft", "count": 15, "risk_level": "LOW", "last_updated": "Just now"},
        ]


# ============================================================
# 4) COMPLAINT MANAGER (Store + Track Complaints)
# ============================================================
class ComplaintManager:
    def __init__(self):
        self.complaints = []

    def _generate_ack(self):
        return "CG" + str(random.randint(100000, 999999))

    def add_complaint(self, user_name, user_email, complaint_text, detected_crimes, files_count):
        ack = self._generate_ack()
        timestamp = datetime.now().strftime("%Y-%m-%d %I:%M %p")
        is_new_crime = True if "Unknown" in detected_crimes else False

        complaint = {
            "acknowledgment_number": ack,
            "user_name": user_name,
            "user_email": user_email,
            "complaint_text": complaint_text,
            "detected_crimes": detected_crimes,
            "files_count": files_count,
            "timestamp": timestamp,
            "is_new_crime": is_new_crime,
            "status": "Submitted"
        }

        self.complaints.append(complaint)
        return complaint

    def get_all_complaints(self):
        return self.complaints

    def get_complaint_by_ack_number(self, ack_number):
        for c in self.complaints:
            if c["acknowledgment_number"] == ack_number:
                return c
        return None


# ============================================================
# 5) INITIALIZE SYSTEM
# ============================================================
print("\n" + "=" * 60)
print("INITIALIZING CYBERGUARDIAN AI SYSTEM")
print("=" * 60)
app.config["DETECTOR"] = CyberCrimeDetector()
app.config["CHATBOT"] = CyberBot()
app.config["HOTSPOT_GEN"] = HotspotGenerator()
app.config["COMPLAINT_MGR"] = ComplaintManager()
print("=" * 60 + "\n")


# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def home():
    """Main homepage"""
    return render_template("index.html")


@app.route("/submit-complaint", methods=["POST"])
def submit_complaint():
    """Handle complaint submission with ML-based detection"""
    try:
        data = request.get_json()
        user_name = data.get("user_name", "")
        user_email = data.get("user_email", "")
        complaint_text = data.get("complaint_text", "")
        files_count = data.get("files_count", 0)

        if not complaint_text:
            return jsonify({"error": "Complaint text is required"}), 400

        detector = app.config.get('DETECTOR')
        complaint_mgr = app.config.get('COMPLAINT_MGR')

        if not detector or not complaint_mgr:
            return jsonify({"error": "System not initialized"}), 500

        detected_crimes = detector.detect(complaint_text)
        complaint = complaint_mgr.add_complaint(
            user_name, user_email, complaint_text, detected_crimes, files_count
        )

        return jsonify({
            "success": True,
            "acknowledgment_number": complaint["acknowledgment_number"],
            "detected_crimes": detected_crimes,
            "is_new_crime": complaint["is_new_crime"],
            "timestamp": complaint["timestamp"]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/detect-cybercrime", methods=["POST"])
def detect_cybercrime():
    """Detect cybercrime type from text using ML model"""
    try:
        data = request.get_json()
        complaint_text = data.get("complaint_text", "")

        if not complaint_text:
            return jsonify({"error": "Complaint text is required"}), 400

        detector = app.config.get('DETECTOR')
        if not detector:
            return jsonify({"error": "Detector not initialized"}), 500

        detected_crimes = detector.detect(complaint_text)

        return jsonify({
            "success": True,
            "detected_crimes": detected_crimes
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/get-hotspots", methods=["GET"])
def get_hotspots():
    """Get cybercrime hotspot data for mapping"""
    try:
        hotspot_gen = app.config.get('HOTSPOT_GEN')
        if not hotspot_gen:
            return jsonify({"error": "Hotspot generator not initialized"}), 500

        hotspots = hotspot_gen.generate_hotspots()

        return jsonify({
            "success": True,
            "hotspots": hotspots
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/chatbot", methods=["POST"])
def chatbot():
    """Handle chatbot queries using LSTM model"""
    try:
        data = request.get_json()
        user_message = data.get("message", "")

        if not user_message:
            return jsonify({"error": "Message is required"}), 400

        chatbot_instance = app.config.get('CHATBOT')
        if not chatbot_instance:
            return jsonify({"error": "Chatbot not initialized"}), 500

        response = chatbot_instance.get_response(user_message)

        return jsonify({
            "success": True,
            "response": response
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/get-complaints", methods=["GET"])
def get_complaints():
    """Get all complaints"""
    try:
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        if not complaint_mgr:
            return jsonify({"error": "Complaint manager not initialized"}), 500

        complaints = complaint_mgr.get_all_complaints()

        return jsonify({
            "success": True,
            "complaints": complaints,
            "total_count": len(complaints)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/track-complaint/<ack_number>", methods=["GET"])
def track_complaint(ack_number):
    """Track complaint by acknowledgment number"""
    try:
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        if not complaint_mgr:
            return jsonify({"error": "Complaint manager not initialized"}), 500

        complaint = complaint_mgr.get_complaint_by_ack_number(ack_number)

        if not complaint:
            return jsonify({"error": "Complaint not found"}), 404

        return jsonify({
            "success": True,
            "complaint": complaint
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "CyberGuardian AI",
        "version": "2.0 (ML-Based)"
    }), 200


# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


from flask import Flask, render_template, request, jsonify
import os
import random
from datetime import datetime
import re

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max file size


# ============================================================
# 1) CYBERCRIME DETECTOR (Keyword based - accurate for portal)
# ============================================================
class CyberCrimeDetector:
    def __init__(self):
        self.crime_keywords = {
            "Phishing": [
                "otp", "one time password", "verification code", "click link", "click here",
                "kyc", "update kyc", "account blocked", "bank link", "fake link",
                "sbi", "hdfc", "icici", "axis", "upi link", "confirm account"
            ],
            "Hacking": [
                "hacked", "unauthorized login", "unknown device", "password changed",
                "someone logged in", "account hacked", "gmail hacked", "instagram hacked",
                "facebook hacked", "login alert"
            ],
            "Ransomware": [
                "ransom", "files locked", "encrypted", "pay money", "bitcoin",
                "decryption key", "your files are encrypted", "unlock files"
            ],
            "Identity Theft": [
                "aadhar", "aadhaar", "pan", "passport", "id proof", "documents stolen",
                "someone using my name", "fake profile", "using my photo"
            ],
            "Cyberbullying": [
                "bully", "bullying", "harassment", "threat", "abuse", "blackmail",
                "stalking", "trolling", "morphed", "nude", "bad messages"
            ],
            "Online Fraud": [
                "fraud", "scam", "money debited", "upi fraud", "transaction failed",
                "google pay", "gpay", "phonepe", "paytm", "loan app", "fake job",
                "olx scam", "amazon scam", "flipkart scam"
            ]
        }

    def _clean_text(self, text: str) -> str:
        text = text.lower().strip()
        text = re.sub(r"\s+", " ", text)
        return text

    def detect(self, complaint_text: str):
        text = self._clean_text(complaint_text)
        detected = []

        for crime, keywords in self.crime_keywords.items():
            for kw in keywords:
                if kw in text:
                    detected.append(crime)
                    break

        if not detected:
            detected = ["Unknown"]

        return detected


# ============================================================
# 2) CHATBOT (Predefined kid-friendly responses)
# ============================================================
class CyberBot:
    def __init__(self):
        self.responses = {
            "phishing": "Phishing means a bad person sends a fake message or link to steal your OTP or password. Never click unknown links 😊",
            "hacking": "Hacking means someone enters your account without permission. Like someone opening your bag without asking!",
            "ransomware": "Ransomware means your files get locked and the bad person asks money to unlock them. Don’t pay! Tell elders immediately.",
            "identity theft": "Identity theft means someone uses your Aadhaar/PAN/photo to pretend they are you. Like wearing your school ID and acting like you!",
            "cyberbullying": "Cyberbullying means someone is hurting or threatening you online. Block them and tell your parents/teacher.",
            "online fraud": "Online fraud means someone tricks you and steals your money online. Like a cheat person taking your coins!"
        }

    def get_response(self, user_message: str):
        msg = user_message.lower()

        # Match by keywords
        if ("otp" in msg) or ("link" in msg) or ("phishing" in msg) or ("kyc" in msg):
            return self.responses["phishing"]

        if ("hack" in msg) or ("hacked" in msg) or ("password" in msg) or ("unknown device" in msg):
            return self.responses["hacking"]

        if ("ransom" in msg) or ("files locked" in msg) or ("encrypted" in msg) or ("bitcoin" in msg):
            return self.responses["ransomware"]

        if ("aadhaar" in msg) or ("aadhar" in msg) or ("pan" in msg) or ("identity" in msg) or ("documents" in msg):
            return self.responses["identity theft"]

        if ("bully" in msg) or ("harass" in msg) or ("threat" in msg) or ("blackmail" in msg) or ("abuse" in msg):
            return self.responses["cyberbullying"]

        if ("fraud" in msg) or ("scam" in msg) or ("money" in msg) or ("upi" in msg) or ("transaction" in msg):
            return self.responses["online fraud"]

        return "I can help 😊 Tell me if it is OTP scam, hacked account, money fraud, bullying, or files locked."


# ============================================================
# 3) HOTSPOT GENERATOR (Top Indian Cities for Map)
# ============================================================
class HotspotGenerator:
    def generate_hotspots(self):
        # You can make this dynamic later using DB
        return [
            {"city": "Hyderabad", "state": "Telangana", "lat": 17.3850, "lng": 78.4867,
             "crime_type": "Phishing", "count": 45, "risk_level": "HIGH", "last_updated": "Just now"},

            {"city": "Bengaluru", "state": "Karnataka", "lat": 12.9716, "lng": 77.5946,
             "crime_type": "Online Fraud", "count": 38, "risk_level": "HIGH", "last_updated": "Just now"},

            {"city": "Mumbai", "state": "Maharashtra", "lat": 19.0760, "lng": 72.8777,
             "crime_type": "Hacking", "count": 28, "risk_level": "MEDIUM", "last_updated": "Just now"},

            {"city": "Delhi", "state": "Delhi", "lat": 28.6139, "lng": 77.2090,
             "crime_type": "Cyberbullying", "count": 22, "risk_level": "MEDIUM", "last_updated": "Just now"},

            {"city": "Chennai", "state": "Tamil Nadu", "lat": 13.0827, "lng": 80.2707,
             "crime_type": "Identity Theft", "count": 15, "risk_level": "LOW", "last_updated": "Just now"},
        ]


# ============================================================
# 4) COMPLAINT MANAGER (Store + Track Complaints)
# ============================================================
class ComplaintManager:
    def __init__(self):
        self.complaints = []

    def _generate_ack(self):
        return "CG" + str(random.randint(100000, 999999))

    def add_complaint(self, user_name, user_email, complaint_text, detected_crimes, files_count):
        ack = self._generate_ack()
        timestamp = datetime.now().strftime("%Y-%m-%d %I:%M %p")

        is_new_crime = True if "Unknown" in detected_crimes else False

        complaint = {
            "acknowledgment_number": ack,
            "user_name": user_name,
            "user_email": user_email,
            "complaint_text": complaint_text,
            "detected_crimes": detected_crimes,
            "files_count": files_count,
            "timestamp": timestamp,
            "is_new_crime": is_new_crime,
            "status": "Submitted"
        }

        self.complaints.append(complaint)
        return complaint

    def get_all_complaints(self):
        return self.complaints

    def get_complaint_by_ack_number(self, ack_number):
        for c in self.complaints:
            if c["acknowledgment_number"] == ack_number:
                return c
        return None


# ============================================================
# 5) INITIALIZE SYSTEM (Important)
# ============================================================
app.config["DETECTOR"] = CyberCrimeDetector()
app.config["CHATBOT"] = CyberBot()
app.config["HOTSPOT_GEN"] = HotspotGenerator()
app.config["COMPLAINT_MGR"] = ComplaintManager()
app.config["VOICE_HANDLER"] = VoiceHandler()


# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def home():
    """Main homepage"""
    return render_template("index.html")


@app.route("/submit-complaint", methods=["POST"])
def submit_complaint():
    """Handle complaint submission with NLP detection"""
    try:
        data = request.get_json()

        user_name = data.get("user_name", "")
        user_email = data.get("user_email", "")
        complaint_text = data.get("complaint_text", "")
        files_count = data.get("files_count", 0)
        city = data.get("city", "")  # NEW: Capture city
        state = data.get("state", "")  # NEW: Capture state

        if not complaint_text:
            return jsonify({"error": "Complaint text is required"}), 400

        detector = app.config.get('DETECTOR')
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        hotspot_mgr = app.config.get('HOTSPOT_MGR')
        city_tracker = app.config.get('CITY_TRACKER')  # NEW

        if not detector or not complaint_mgr:
            return jsonify({"error": "System not initialized"}), 500

        detected_crimes = detector.detect(complaint_text)

        complaint = complaint_mgr.add_complaint(
            user_name, user_email, complaint_text, detected_crimes, files_count
        )

        # Log to hotspot manager for analytics and model retraining
        if hotspot_mgr:
            primary_crime = detected_crimes[0] if detected_crimes else "Unknown"
            hotspot_mgr.log_complaint(user_name, user_email, complaint_text, primary_crime, 0.95)

        # NEW: Log to city hotspot tracker
        if city_tracker and city and state:
            primary_crime = detected_crimes[0] if detected_crimes else "Unknown"
            city_tracker.log_city_complaint(city, state, primary_crime, complaint_text, 0.95)
            print(f"[CITY_TRACKER] Logged complaint from {city}, {state}")

        return jsonify({
            "success": True,
            "acknowledgment_number": complaint["acknowledgment_number"],
            "detected_crimes": detected_crimes,
            "is_new_crime": complaint["is_new_crime"],
            "timestamp": complaint["timestamp"],
            "location": f"{city}, {state}" if city and state else "Not provided"  # NEW
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/detect-cybercrime", methods=["POST"])
def detect_cybercrime():
    """Detect cybercrime type from text"""
    try:
        data = request.get_json()
        complaint_text = data.get("complaint_text", "")

        if not complaint_text:
            return jsonify({"error": "Complaint text is required"}), 400

        detector = app.config.get('DETECTOR')
        if not detector:
            return jsonify({"error": "Detector not initialized"}), 500

        detected_crimes = detector.detect(complaint_text)

        return jsonify({
            "success": True,
            "detected_crimes": detected_crimes
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/get-hotspots", methods=["GET"])
def get_hotspots():
    """Get cybercrime hotspot data for mapping"""
    try:
        hotspot_gen = app.config.get('HOTSPOT_GEN')
        if not hotspot_gen:
            return jsonify({"error": "Hotspot generator not initialized"}), 500

        hotspots = hotspot_gen.generate_hotspots()

        return jsonify({
            "success": True,
            "hotspots": hotspots
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/chatbot", methods=["POST"])
def chatbot():
    """Handle chatbot queries"""
    try:
        data = request.get_json()
        user_message = data.get("message", "")

        if not user_message:
            return jsonify({"error": "Message is required"}), 400

        chatbot_instance = app.config.get('CHATBOT')
        if not chatbot_instance:
            return jsonify({"error": "Chatbot not initialized"}), 500

        response = chatbot_instance.get_response(user_message)

        return jsonify({
            "success": True,
            "response": response
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/get-complaints", methods=["GET"])
def get_complaints():
    """Get all complaints"""
    try:
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        if not complaint_mgr:
            return jsonify({"error": "Complaint manager not initialized"}), 500

        complaints = complaint_mgr.get_all_complaints()

        return jsonify({
            "success": True,
            "complaints": complaints,
            "total_count": len(complaints)
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/track-complaint/<ack_number>", methods=["GET"])
def track_complaint(ack_number):
    """Track complaint by acknowledgment number"""
    try:
        complaint_mgr = app.config.get('COMPLAINT_MGR')
        if not complaint_mgr:
            return jsonify({"error": "Complaint manager not initialized"}), 500

        complaint = complaint_mgr.get_complaint_by_ack_number(ack_number)

        if not complaint:
            return jsonify({"error": "Complaint not found"}), 404

        return jsonify({
            "success": True,
            "complaint": complaint
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/test-voice", methods=["GET"])
def test_voice():
    return jsonify({"message": "Voice routes are working!"})

print("TEST VOICE ROUTE REGISTERED!")

print("VOICE ROUTES REGISTERED!")

@app.route("/voice-to-text", methods=["POST"])
def voice_to_text():
    """Convert voice audio to text for complaint input"""
    try:
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"}), 400

        audio_file = request.files['audio']
        if audio_file.filename == '':
            return jsonify({"error": "No audio file selected"}), 400

        # Read audio data
        audio_data = audio_file.read()
        
        print(f"\n{'='*60}")
        print(f"[VOICE] Received audio file: {audio_file.filename}")
        print(f"[VOICE] Audio data size: {len(audio_data)} bytes")
        print(f"[VOICE] Content-Type: {audio_file.content_type}")
        print(f"[VOICE] Processing audio...")
        print(f"{'='*60}")

        # Convert speech to text
        voice_handler = app.config.get('VOICE_HANDLER')
        if not voice_handler:
            return jsonify({"error": "Voice handler not initialized"}), 500

        text = voice_handler.speech_to_text(audio_data)
        
        print(f"[VOICE] Recognition result: {text}")
        print(f"{'='*60}\n")

        return jsonify({
            "success": True,
            "text": text
        })

    except Exception as e:
        print(f"[VOICE] Error: {e}")
        print(f"{'='*60}\n")
        return jsonify({"error": str(e)}), 400


@app.route("/text-to-speech/<crime_type>", methods=["GET"])
def text_to_speech(crime_type):
    """Convert crime detection result to speech"""
    try:
        voice_handler = app.config.get('VOICE_HANDLER')
        if not voice_handler:
            return jsonify({"error": "Voice handler not initialized"}), 500

        # Generate voice announcement
        audio_data = voice_handler.announce_crime_detection(crime_type)

        if audio_data:
            # Return audio file
            return send_file(
                io.BytesIO(audio_data),
                mimetype='audio/wav',
                as_attachment=True,
                download_name=f'crime_alert_{crime_type}.wav'
            )
        else:
            return jsonify({"error": "Failed to generate speech"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/submit-voice-complaint", methods=["POST"])
def submit_voice_complaint():
    """Handle voice-based complaint submission"""
    try:
        if 'audio' not in request.files:
            return jsonify({"error": "No audio file provided"}), 400

        audio_file = request.files['audio']
        user_name = request.form.get('user_name', 'Voice User')
        user_email = request.form.get('user_email', '')

        if audio_file.filename == '':
            return jsonify({"error": "No audio file selected"}), 400

        # Convert voice to text
        voice_handler = app.config.get('VOICE_HANDLER')
        detector = app.config.get('DETECTOR')
        complaint_mgr = app.config.get('COMPLAINT_MGR')

        if not voice_handler or not detector or not complaint_mgr:
            return jsonify({"error": "System not initialized"}), 500

        # Convert speech to text
        audio_data = audio_file.read()
        complaint_text = voice_handler.speech_to_text(audio_data)

        if "Could not understand" in complaint_text or "Error" in complaint_text:
            return jsonify({"error": complaint_text}), 400

        # Detect crime type
        detected_crimes = detector.detect(complaint_text)

        # Submit complaint
        complaint = complaint_mgr.add_complaint(
            user_name, user_email, complaint_text, detected_crimes, 0
        )

        return jsonify({
            "success": True,
            "acknowledgment_number": complaint["acknowledgment_number"],
            "detected_crimes": detected_crimes,
            "complaint_text": complaint_text,
            "is_new_crime": complaint["is_new_crime"],
            "timestamp": complaint["timestamp"]
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 400


# Error handlers
@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error"}), 500


# ============================================================
# CITY HOTSPOT ROUTES
# ============================================================

@app.route("/api/city-hotspots", methods=["GET"])
def get_city_hotspots():
    """Get all city hotspots sorted by risk level"""
    try:
        city_tracker = app.config.get('CITY_TRACKER')
        if not city_tracker:
            return jsonify({"error": "City tracker not initialized"}), 500
        
        limit = request.args.get('limit', default=20, type=int)
        sort_by = request.args.get('sort', default='risk')
        
        hotspots = city_tracker.get_city_hotspots(sort_by=sort_by, limit=limit)
        
        return jsonify({
            "success": True,
            "hotspots": hotspots,
            "count": len(hotspots)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/city/<city_name>", methods=["GET"])
def get_city_details(city_name):
    """Get detailed crime breakdown for a specific city"""
    try:
        city_tracker = app.config.get('CITY_TRACKER')
        if not city_tracker:
            return jsonify({"error": "City tracker not initialized"}), 500
        
        result = city_tracker.get_city_crime_breakdown(city_name)
        
        if not result:
            return jsonify({"error": f"City '{city_name}' not found"}), 404
        
        return jsonify({
            "success": True,
            "data": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/state/<state_code>", methods=["GET"])
def get_state_summary(state_code):
    """Get summary of all cities in a state"""
    try:
        city_tracker = app.config.get('CITY_TRACKER')
        if not city_tracker:
            return jsonify({"error": "City tracker not initialized"}), 500
        
        result = city_tracker.get_state_summary(state_code)
        
        if not result:
            return jsonify({"error": f"State '{state_code}' not found"}), 404
        
        return jsonify({
            "success": True,
            "data": result
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/emerging-hotspots", methods=["GET"])
def get_emerging_hotspots():
    """Get emerging hotspots (rapid increase in past 7 days)"""
    try:
        city_tracker = app.config.get('CITY_TRACKER')
        if not city_tracker:
            return jsonify({"error": "City tracker not initialized"}), 500
        
        threshold = request.args.get('days', default=7, type=int)
        emerging = city_tracker.identify_emerging_hotspots(threshold_days=threshold)
        
        return jsonify({
            "success": True,
            "emerging_hotspots": emerging,
            "count": len(emerging)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/city-statistics", methods=["GET"])
def get_city_statistics():
    """Get overall city statistics"""
    try:
        city_tracker = app.config.get('CITY_TRACKER')
        if not city_tracker:
            return jsonify({"error": "City tracker not initialized"}), 500
        
        stats = city_tracker.get_statistics()
        
        if not stats:
            return jsonify({"error": "No city statistics available"}), 404
        
        return jsonify({
            "success": True,
            "statistics": stats
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/export-city-data", methods=["GET"])
def export_city_data():
    """Export city hotspot data for visualization"""
    try:
        city_tracker = app.config.get('CITY_TRACKER')
        if not city_tracker:
            return jsonify({"error": "City tracker not initialized"}), 500
        
        format_type = request.args.get('format', default='json')
        export_file = city_tracker.export_city_data(format=format_type)
        
        if not export_file:
            return jsonify({"error": "Invalid format"}), 400
        
        # Return file download
        with open(export_file, 'r') as f:
            content = f.read()
        
        return jsonify({
            "success": True,
            "message": f"Data exported as {format_type}",
            "file": export_file
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 400


print("CITY HOTSPOT ROUTES REGISTERED!")

# Run
if __name__ == "__main__":
    import os
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_ENV', 'development') == 'development'
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
