"""
Hotspot Update System for CyberGuardian AI
Manages regular updates to:
1. ML Model Training Data
2. Crime Detection Keywords/Rules
3. Complaint Analytics
4. Chatbot Intent Data
"""

import json
import os
import pickle
import joblib
import pandas as pd
from datetime import datetime
from pathlib import Path
import shutil
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import warnings
warnings.filterwarnings('ignore')

class HotspotManager:
    def __init__(self):
        self.data_dir = "hotspot_data"
        self.backup_dir = "backups"
        self.logs_dir = "update_logs"
        
        # Create necessary directories
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)
        
        self.new_training_data_file = os.path.join(self.data_dir, "new_training_data.json")
        self.keywords_file = os.path.join(self.data_dir, "keywords.json")
        self.complaints_log_file = os.path.join(self.data_dir, "complaints_log.json")
        self.update_log_file = os.path.join(self.logs_dir, "update_history.log")

    def log_update(self, action, status, details=""):
        """Log all update activities"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {action}: {status} | {details}\n"
        with open(self.update_log_file, 'a') as f:
            f.write(log_entry)
        print(log_entry.strip())

    def backup_models(self):
        """Backup current models before retraining"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        files_to_backup = [
            'crime_detection_model.pkl',
            'chatbot_intent_model.pkl'
        ]
        
        for file in files_to_backup:
            if os.path.exists(file):
                backup_file = os.path.join(
                    self.backup_dir, 
                    f"{Path(file).stem}_backup_{timestamp}{Path(file).suffix}"
                )
                shutil.copy2(file, backup_file)
                print(f"✓ Backed up: {backup_file}")
        
        self.log_update("BACKUP", "SUCCESS", f"Models backed up with timestamp {timestamp}")

    def add_training_data(self, complaint_text, crime_type, intent_text="", intent_label=""):
        """Add new training data from user complaints"""
        data = {}
        if os.path.exists(self.new_training_data_file):
            with open(self.new_training_data_file, 'r') as f:
                data = json.load(f)
        
        if 'crimes' not in data:
            data['crimes'] = []
        if 'intents' not in data:
            data['intents'] = []
        
        # Add crime data
        data['crimes'].append({
            'text': complaint_text,
            'label': crime_type,
            'timestamp': datetime.now().isoformat()
        })
        
        # Add intent data if provided
        if intent_text and intent_label:
            data['intents'].append({
                'text': intent_text,
                'label': intent_label,
                'timestamp': datetime.now().isoformat()
            })
        
        with open(self.new_training_data_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.log_update("ADD_TRAINING", "SUCCESS", f"Crime: {crime_type}, Intent: {intent_label}")

    def update_keywords(self, crime_type, new_keywords):
        """Update cybercrime detection keywords"""
        keywords = {}
        if os.path.exists(self.keywords_file):
            with open(self.keywords_file, 'r') as f:
                keywords = json.load(f)
        
        if crime_type not in keywords:
            keywords[crime_type] = []
        
        # Add new keywords, avoid duplicates
        keywords[crime_type].extend([k for k in new_keywords if k not in keywords[crime_type]])
        
        with open(self.keywords_file, 'w') as f:
            json.dump(keywords, f, indent=2)
        
        self.log_update("UPDATE_KEYWORDS", "SUCCESS", f"Updated {crime_type} with {len(new_keywords)} keywords")

    def log_complaint(self, user_name, email, complaint_text, detected_crime, confidence):
        """Log user complaint for analytics"""
        complaint = {
            'timestamp': datetime.now().isoformat(),
            'user_name': user_name,
            'email': email,
            'complaint': complaint_text,
            'detected_crime': detected_crime,
            'confidence': confidence
        }
        
        complaints = []
        if os.path.exists(self.complaints_log_file):
            with open(self.complaints_log_file, 'r') as f:
                complaints = json.load(f)
        
        complaints.append(complaint)
        
        with open(self.complaints_log_file, 'w') as f:
            json.dump(complaints, f, indent=2)

    def retrain_models(self):
        """Retrain ML models with new data"""
        print("\n" + "="*60)
        print("RETRAINING ML MODELS WITH NEW DATA")
        print("="*60)
        
        # Load original training data from train_models.py
        import train_models
        
        original_crime_data = train_models.cybercrime_training_data
        original_intent_data = train_models.chatbot_training_data
        
        # Load new training data
        combined_crime_data = list(original_crime_data)
        combined_intent_data = list(original_intent_data)
        
        if os.path.exists(self.new_training_data_file):
            with open(self.new_training_data_file, 'r') as f:
                new_data = json.load(f)
                
                # Add new crime data
                for item in new_data.get('crimes', []):
                    combined_crime_data.append((item['text'], item['label']))
                
                # Add new intent data
                for item in new_data.get('intents', []):
                    combined_intent_data.append((item['text'], item['label']))
        
        # Backup old models
        self.backup_models()
        
        # Train crime detection model
        print("\n[1/2] Training Crime Detection Model...")
        X_crimes = [text for text, _ in combined_crime_data]
        y_crimes = [label for _, label in combined_crime_data]
        
        crime_model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1, 2))),
            ('classifier', MultinomialNB())
        ])
        
        crime_model.fit(X_crimes, y_crimes)
        joblib.dump(crime_model, 'crime_detection_model.pkl')
        
        print(f"✓ Crime Detection Model trained!")
        print(f"  Total samples: {len(X_crimes)} (Original: {len(original_crime_data)}, New: {len(X_crimes) - len(original_crime_data)})")
        
        # Train chatbot intent model
        print("\n[2/2] Training Chatbot Intent Model...")
        X_intents = [text for text, _ in combined_intent_data]
        y_intents = [label for _, label in combined_intent_data]
        
        intent_model = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=500, stop_words='english', ngram_range=(1, 2))),
            ('classifier', MultinomialNB())
        ])
        
        intent_model.fit(X_intents, y_intents)
        joblib.dump(intent_model, 'chatbot_intent_model.pkl')
        
        print(f"✓ Chatbot Intent Model trained!")
        print(f"  Total samples: {len(X_intents)} (Original: {len(original_intent_data)}, New: {len(X_intents) - len(original_intent_data)})")
        
        self.log_update("RETRAIN_MODELS", "SUCCESS", 
                       f"Crime: {len(X_crimes)} samples, Intent: {len(X_intents)} samples")
        
        print("\n" + "="*60)
        print("✓ MODELS RETRAINED SUCCESSFULLY!")
        print("="*60)

    def get_complaint_analytics(self):
        """Generate analytics from complaint logs"""
        if not os.path.exists(self.complaints_log_file):
            print("No complaints logged yet.")
            return None
        
        with open(self.complaints_log_file, 'r') as f:
            complaints = json.load(f)
        
        df = pd.DataFrame(complaints)
        
        print("\n" + "="*60)
        print("COMPLAINT ANALYTICS")
        print("="*60)
        print(f"\nTotal Complaints: {len(complaints)}")
        print(f"\nCrime Type Distribution:")
        print(df['detected_crime'].value_counts())
        print(f"\nAverage Confidence: {df['confidence'].astype(float).mean():.2%}")
        print(f"\nLatest Complaints:")
        print(df.tail(5)[['timestamp', 'user_name', 'detected_crime', 'confidence']])
        
        return df

    def show_update_history(self, last_n=20):
        """Show recent update history"""
        if not os.path.exists(self.update_log_file):
            print("No update history yet.")
            return
        
        with open(self.update_log_file, 'r') as f:
            lines = f.readlines()
        
        print("\n" + "="*60)
        print(f"RECENT UPDATE HISTORY (Last {last_n})")
        print("="*60)
        for line in lines[-last_n:]:
            print(line.strip())

    def status_report(self):
        """Generate comprehensive status report"""
        print("\n" + "="*60)
        print("HOTSPOT STATUS REPORT")
        print("="*60)
        
        print(f"\n📊 System Status:")
        print(f"  Data Directory: {self.data_dir}")
        print(f"  Backup Directory: {self.backup_dir}")
        print(f"  Update Log Directory: {self.logs_dir}")
        
        print(f"\n📈 Pending Updates:")
        if os.path.exists(self.new_training_data_file):
            with open(self.new_training_data_file, 'r') as f:
                data = json.load(f)
            print(f"  New Training Samples: {len(data.get('crimes', []))} crimes, {len(data.get('intents', []))} intents")
        else:
            print(f"  New Training Samples: None")
        
        if os.path.exists(self.keywords_file):
            with open(self.keywords_file, 'r') as f:
                keywords = json.load(f)
            print(f"  Updated Keywords: {len(keywords)} crime types")
        else:
            print(f"  Updated Keywords: None")
        
        print(f"\n📋 Models:")
        for model_file in ['crime_detection_model.pkl', 'chatbot_intent_model.pkl']:
            if os.path.exists(model_file):
                size_mb = os.path.getsize(model_file) / (1024*1024)
                print(f"  ✓ {model_file} ({size_mb:.2f} MB)")
            else:
                print(f"  ✗ {model_file} (NOT FOUND)")
        
        print(f"\n💾 Backups:")
        backup_files = os.listdir(self.backup_dir) if os.path.exists(self.backup_dir) else []
        print(f"  Total Backups: {len(backup_files)}")
        
        self.get_complaint_analytics()
        self.show_update_history()

# ==========================================
# INTERACTIVE MENU
# ==========================================
def main():
    manager = HotspotManager()
    
    print("\n" + "="*60)
    print("🔥 CYBERGUARDIAN AI - HOTSPOT UPDATE MANAGER")
    print("="*60)
    
    while True:
        print("\n📌 MENU:")
        print("1. Add new training data from complaint")
        print("2. Update crime detection keywords")
        print("3. Retrain ML models")
        print("4. View complaint analytics")
        print("5. View update history")
        print("6. Generate status report")
        print("7. Exit")
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == '1':
            print("\n--- Add Training Data ---")
            complaint = input("Complaint text: ").strip()
            crime_type = input("Crime type: ").strip()
            intent = input("Intent text (optional): ").strip()
            intent_label = input("Intent label (optional): ").strip()
            
            manager.add_training_data(complaint, crime_type, intent, intent_label)
            print("✓ Training data added!")
        
        elif choice == '2':
            print("\n--- Update Keywords ---")
            crime_type = input("Crime type: ").strip()
            keywords_input = input("Keywords (comma-separated): ").strip()
            keywords = [k.strip() for k in keywords_input.split(',')]
            
            manager.update_keywords(crime_type, keywords)
            print("✓ Keywords updated!")
        
        elif choice == '3':
            confirm = input("\n⚠️  This will retrain models. Continue? (yes/no): ").strip().lower()
            if confirm == 'yes':
                manager.retrain_models()
            else:
                print("Cancelled.")
        
        elif choice == '4':
            manager.get_complaint_analytics()
        
        elif choice == '5':
            last_n = input("Show last N entries (default 20): ").strip()
            last_n = int(last_n) if last_n.isdigit() else 20
            manager.show_update_history(last_n)
        
        elif choice == '6':
            manager.status_report()
        
        elif choice == '7':
            print("\n✓ Exiting... Hotspots ready for deployment!")
            break
        
        else:
            print("Invalid option. Try again.")

if __name__ == "__main__":
    main()
