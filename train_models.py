"""
Train ML Models for Cybercrime Detection and Chatbot
Using scikit-learn only (no TensorFlow required)
This script trains two models:
1. Cybercrime Classifier: Predicts crime type from complaint text (Naive Bayes + TF-IDF)
2. Chatbot Intent Classifier: Predicts user intent and generates appropriate response (Naive Bayes + TF-IDF)
"""

import numpy as np
import pandas as pd
import re
import pickle
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

# ==========================================
# 1. CYBERCRIME DETECTION - TRAINING DATA
# ==========================================

cybercrime_training_data = [
    # PHISHING (50 samples)
    ("I received a message asking me to click a link and enter my OTP", "Phishing"),
    ("Someone sent me a fake bank link and asked for my KYC details", "Phishing"),
    ("I got an SMS saying my account is blocked, need to verify", "Phishing"),
    ("Received WhatsApp message with UPI link for lottery prize claim", "Phishing"),
    ("Got email from SBI asking to confirm my account via link", "Phishing"),
    ("Someone impersonating HDFC bank asked for my CVV", "Phishing"),
    ("Received fake verification code request via email", "Phishing"),
    ("Got SMS asking to click link to update my Aadhar KYC", "Phishing"),
    ("Fake ICICI bank portal asked me to enter my credentials", "Phishing"),
    ("Received message asking to verify my account immediately", "Phishing"),
    ("Got OTP request I didn't initiate", "Phishing"),
    ("Someone sent phishing link pretending to be my bank", "Phishing"),
    ("Received fake government portal link", "Phishing"),
    ("Got message about account verification with suspicious link", "Phishing"),
    ("Fake Amazon link sent to update payment information", "Phishing"),
    ("Received email asking for banking credentials", "Phishing"),
    ("Got fake WhatsApp message about prize claim", "Phishing"),
    ("Someone sent password reset link I didn't request", "Phishing"),
    ("Received SMS about package delivery with tracking link", "Phishing"),
    ("Got email about account security with malicious link", "Phishing"),
    ("Fake government survey asking for personal details", "Phishing"),
    ("Received message asking to confirm one time password", "Phishing"),
    ("Got suspicious link claiming free rewards", "Phishing"),
    ("Received email asking to verify payment card details", "Phishing"),
    ("Someone sent fake bank notification link", "Phishing"),
    ("Got message asking to update account information urgently", "Phishing"),
    ("Received fake job application verification link", "Phishing"),
    ("Got email about unclaimed lottery prize", "Phishing"),
    ("Received message with fake mutual fund investment link", "Phishing"),
    ("Someone impersonating PayPal asked for login details", "Phishing"),
    ("Got SMS asking to claim insurance benefits", "Phishing"),
    ("Received fake e-commerce login verification link", "Phishing"),
    ("Got message about credit card verification", "Phishing"),
    ("Received fake government scheme enrollment link", "Phishing"),
    ("Got email asking to confirm identity for account unlock", "Phishing"),
    ("Received message about tax refund with verification link", "Phishing"),
    ("Got fake Facebook login verification link", "Phishing"),
    ("Someone sent malicious email with billing details link", "Phishing"),
    ("Received SMS about parcel delivery verification", "Phishing"),
    ("Got message asking to resubmit KYC details", "Phishing"),
    ("Received fake Aadhaar update notification", "Phishing"),
    ("Got email about PayPal account verification", "Phishing"),
    ("Someone sent fake Google account security alert", "Phishing"),
    ("Received message about bank account compromise", "Phishing"),
    ("Got SMS about mobile recharge plan update", "Phishing"),
    ("Received email asking to activate account access", "Phishing"),
    ("Got fake airline booking confirmation link", "Phishing"),
    ("Someone sent email about credit card fraud protection", "Phishing"),
    ("Received message about insurance claim settlement", "Phishing"),
    ("Got SMS asking to download app for account verification", "Phishing"),
    
    # HACKING (40 samples)
    ("My Gmail account was hacked and someone changed my password", "Hacking"),
    ("Someone logged into my Instagram from an unknown device", "Hacking"),
    ("My Facebook account was hacked and used to send spam", "Hacking"),
    ("I received login alerts from places I've never been", "Hacking"),
    ("My account password was changed without my permission", "Hacking"),
    ("Someone gained unauthorized access to my bank account", "Hacking"),
    ("My email account shows login from unknown device", "Hacking"),
    ("Received notification that my account was breached", "Hacking"),
    ("Someone hacked my Twitter and posted inappropriate content", "Hacking"),
    ("My Instagram account was compromised and followed strange accounts", "Hacking"),
    ("Unauthorized transactions detected in my online banking", "Hacking"),
    ("My LinkedIn account shows login from suspicious location", "Hacking"),
    ("Someone hacked my email and accessed all my contacts", "Hacking"),
    ("My online shopping account was hacked", "Hacking"),
    ("Received alert about account access from new device", "Hacking"),
    ("My cryptocurrency wallet was hacked and funds stolen", "Hacking"),
    ("Someone compromised my cloud storage account", "Hacking"),
    ("My PayPal account shows unauthorized login attempts", "Hacking"),
    ("Received notification about account takeover attempt", "Hacking"),
    ("My email was breached and used to send spam", "Hacking"),
    ("Someone accessed my personal email without permission", "Hacking"),
    ("My office account was hacked and data stolen", "Hacking"),
    ("Unauthorized person logged into my gaming account", "Hacking"),
    ("My bank account shows suspicious login attempts", "Hacking"),
    ("Someone compromised my work email account", "Hacking"),
    ("My video conferencing account was hacked", "Hacking"),
    ("Received security alert about multiple failed login attempts", "Hacking"),
    ("My social media account was hacked and personal posts deleted", "Hacking"),
    ("Someone accessed my backup codes and account", "Hacking"),
    ("My online dating account was hacked", "Hacking"),
    ("Received notification of account access from unusual location", "Hacking"),
    ("My education portal account shows unauthorized access", "Hacking"),
    ("Someone gained access to my government portal account", "Hacking"),
    ("My medical records account was hacked", "Hacking"),
    ("Received alert about suspicious login activity", "Hacking"),
    ("My account shows multiple active sessions", "Hacking"),
    ("Someone changed my account recovery email", "Hacking"),
    ("My VPN account was compromised", "Hacking"),
    ("Received notification about account lockdown due to breach", "Hacking"),
    ("My personal website was hacked and defaced", "Hacking"),
    
    # RANSOMWARE (30 samples)
    ("All my files on the computer got encrypted and locked", "Ransomware"),
    ("A virus locked my files and demands Bitcoin payment", "Ransomware"),
    ("My computer screen shows ransom demand for unlocking files", "Ransomware"),
    ("Someone encrypted my hard drive and asking for decryption key payment", "Ransomware"),
    ("My files are locked with .crypto extension, asking for ransom", "Ransomware"),
    ("Got a message that my files are encrypted, pay money to unlock", "Ransomware"),
    ("My laptop got infected with ransomware asking for Bitcoin", "Ransomware"),
    ("All documents on my USB drive are encrypted", "Ransomware"),
    ("Computer locked with message demanding cryptocurrency payment", "Ransomware"),
    ("My server was hit with ransomware, all data encrypted", "Ransomware"),
    ("Received ransom note about encrypted personal files", "Ransomware"),
    ("All my work files got locked by malicious software", "Ransomware"),
    ("Someone deployed ransomware on my network", "Ransomware"),
    ("My backup files are also encrypted by ransomware", "Ransomware"),
    ("Got infected with WannaCry ransomware variant", "Ransomware"),
    ("My mobile device got locked with ransom demand", "Ransomware"),
    ("External hard drive shows all files encrypted", "Ransomware"),
    ("Received ransom note in multiple languages on my screen", "Ransomware"),
    ("My database got encrypted and asking for decryption key", "Ransomware"),
    ("Files changed to unknown extension and system locked", "Ransomware"),
    ("Computer showing countdown timer for ransom payment", "Ransomware"),
    ("My shared drive in office got hit with ransomware", "Ransomware"),
    ("Got infected with Petya ransomware", "Ransomware"),
    ("All photos and videos on my computer are encrypted", "Ransomware"),
    ("Received notification about file encryption in progress", "Ransomware"),
    ("My archived emails are now encrypted", "Ransomware"),
    ("Ransomware locked my entire system, can't access anything", "Ransomware"),
    ("Got infected through email attachment, now files locked", "Ransomware"),
    ("My cloud files also got encrypted by ransomware", "Ransomware"),
    ("Received ransom demand in Bitcoin wallet address format", "Ransomware"),
    
    # IDENTITY THEFT (30 samples)
    ("Someone stole my Aadhar card and used it fraudulently", "Identity Theft"),
    ("My PAN card was used by someone else to open bank account", "Identity Theft"),
    ("Someone created fake profile using my photos and information", "Identity Theft"),
    ("My identity documents were stolen and used for loan fraud", "Identity Theft"),
    ("Someone applied for credit card using my personal details", "Identity Theft"),
    ("My Passport number was misused for opening accounts", "Identity Theft"),
    ("Someone impersonating me opened email account", "Identity Theft"),
    ("My personal information was used to create fake accounts", "Identity Theft"),
    ("Someone took loan in my name using my documents", "Identity Theft"),
    ("My birth certificate was stolen and used fraudulently", "Identity Theft"),
    ("Someone used my identity to apply for job", "Identity Theft"),
    ("My driving license details were misused", "Identity Theft"),
    ("Someone created fake social media profile as me", "Identity Theft"),
    ("My voter ID was used without permission", "Identity Theft"),
    ("Someone impersonated me in online transactions", "Identity Theft"),
    ("My educational certificates were used fraudulently", "Identity Theft"),
    ("Someone used my details to purchase goods online", "Identity Theft"),
    ("My personal photos were used for catfishing", "Identity Theft"),
    ("Someone registered business using my name", "Identity Theft"),
    ("My identity was used in matrimonial fraud", "Identity Theft"),
    ("Someone used my face in deepfake video", "Identity Theft"),
    ("My medical records were accessed and misused", "Identity Theft"),
    ("Someone created Google account impersonating me", "Identity Theft"),
    ("My name was used in property fraud", "Identity Theft"),
    ("Someone applied for insurance using my identity", "Identity Theft"),
    ("My signature was forged for legal documents", "Identity Theft"),
    ("Someone stole my resume and applied for jobs", "Identity Theft"),
    ("My identity was used in criminal activity", "Identity Theft"),
    ("Someone used my biometric data fraudulently", "Identity Theft"),
    ("My information was misused for fraudulent purposes", "Identity Theft"),
    
    # CYBERBULLYING (30 samples)
    ("Someone is harassing me with threatening messages online", "Cyberbullying"),
    ("Received abusive comments and threats on my social media", "Cyberbullying"),
    ("Someone is spreading rumors and defaming me online", "Cyberbullying"),
    ("Got blackmailed online with morphed photos", "Cyberbullying"),
    ("Someone is stalking me on social media platforms", "Cyberbullying"),
    ("Received death threats through online messaging", "Cyberbullying"),
    ("Someone is cyberbullying me by spreading fake news", "Cyberbullying"),
    ("Got harassed with continuous abusive messages", "Cyberbullying"),
    ("Someone posted embarrassing photos of me online without consent", "Cyberbullying"),
    ("Received messages asking me to harm myself", "Cyberbullying"),
    ("Someone is impersonating me and posting offensive content", "Cyberbullying"),
    ("Got trolled and mocked publicly on social media", "Cyberbullying"),
    ("Someone is continuously threatening me in comments", "Cyberbullying"),
    ("Received explicit threats to my family members", "Cyberbullying"),
    ("Someone created group to humiliate me online", "Cyberbullying"),
    ("Got harassed for my political views online", "Cyberbullying"),
    ("Someone is sending me hate messages daily", "Cyberbullying"),
    ("Got cyberbullied for my appearance in photos", "Cyberbullying"),
    ("Someone is threatening to expose my private information", "Cyberbullying"),
    ("Received messages asking for private videos with threats", "Cyberbullying"),
    ("Someone is extorting me with threat of sharing private content", "Cyberbullying"),
    ("Got harassed for my religious beliefs online", "Cyberbullying"),
    ("Someone posted revenge porn threatening blackmail", "Cyberbullying"),
    ("Received continuous harassment messages from fake account", "Cyberbullying"),
    ("Someone is insulting me in gaming communities", "Cyberbullying"),
    ("Got targeted abuse for expressing opinions online", "Cyberbullying"),
    ("Someone is spreading defamatory content about me", "Cyberbullying"),
    ("Received messages threatening physical harm", "Cyberbullying"),
    ("Someone is sexually harassing me in chat groups", "Cyberbullying"),
    ("Got targeted harassment by group of people online", "Cyberbullying"),
    
    # ONLINE FRAUD (40 samples)
    ("I was scammed in an online transaction and lost money", "Online Fraud"),
    ("Paid for online order but never received goods", "Online Fraud"),
    ("Someone fraudulently charged my credit card online", "Online Fraud"),
    ("Fell for a fake online job offer and sent money", "Online Fraud"),
    ("Paid for fake online course and never got access", "Online Fraud"),
    ("Money deducted from my UPI account without authorization", "Online Fraud"),
    ("Scammed through fake investment opportunity online", "Online Fraud"),
    ("Paid to fake online seller on marketplace", "Online Fraud"),
    ("Got defrauded in online gambling website", "Online Fraud"),
    ("Someone defrauded me in cryptocurrency trade", "Online Fraud"),
    ("Paid for airline tickets that turned out fake", "Online Fraud"),
    ("Got scammed by fake travel booking website", "Online Fraud"),
    ("Money lost in fake rental scam online", "Online Fraud"),
    ("Defrauded through fake loan app", "Online Fraud"),
    ("Lost money in MLM scheme promoted online", "Online Fraud"),
    ("Scammed by fake dating site catfishing", "Online Fraud"),
    ("Got defrauded by fake refund portal", "Online Fraud"),
    ("Paid to fake online store, never delivered", "Online Fraud"),
    ("Lost money in fake PayPal transaction", "Online Fraud"),
    ("Scammed through fake government grant offer", "Online Fraud"),
    ("Got defrauded in online real estate transaction", "Online Fraud"),
    ("Lost money in fake insurance claim settlement", "Online Fraud"),
    ("Defrauded by fake seller on OLX platform", "Online Fraud"),
    ("Money lost in fake Amazon return fraud", "Online Fraud"),
    ("Scammed through fake mobile phone discount offer", "Online Fraud"),
    ("Lost money in fake education loan offer", "Online Fraud"),
    ("Got defrauded by fake fitness app subscription", "Online Fraud"),
    ("Paid for fake cryptocurrency mining contract", "Online Fraud"),
    ("Scammed by fake freelancing platform", "Online Fraud"),
    ("Lost money in fake business opportunity online", "Online Fraud"),
    ("Got defrauded through fake coupon code redemption", "Online Fraud"),
    ("Paid to fake healthcare provider online", "Online Fraud"),
    ("Money lost in fake product warranty extension", "Online Fraud"),
    ("Scammed through fake bank transfer receipt", "Online Fraud"),
    ("Got defrauded by fake recharge portal", "Online Fraud"),
    ("Lost money in fake reward redemption", "Online Fraud"),
    ("Paid to fake online assessment for job", "Online Fraud"),
    ("Scammed by fake tech support remote access", "Online Fraud"),
    ("Lost money in fake prize claim portal", "Online Fraud"),
    ("Got defrauded through fake vendor marketplace", "Online Fraud"),
]

# ==========================================
# 2. CHATBOT INTENT - TRAINING DATA
# ==========================================

chatbot_training_data = [
    # PHISHING INTENT
    ("What is phishing?", "phishing_info"),
    ("How do I identify phishing messages?", "phishing_info"),
    ("Someone sent me a fake bank link", "phishing_warning"),
    ("I received an OTP request I didn't make", "phishing_warning"),
    ("What should I do if I clicked a phishing link?", "phishing_help"),
    ("How to protect from phishing attacks?", "phishing_help"),
    
    # HACKING INTENT
    ("My account was hacked, what should I do?", "hacking_help"),
    ("How do I know if my account is hacked?", "hacking_question"),
    ("Someone logged into my email", "hacking_warning"),
    ("What is account hacking?", "hacking_info"),
    ("How to prevent account hacking?", "hacking_help"),
    ("I received unauthorized login alert", "hacking_warning"),
    
    # RANSOMWARE INTENT
    ("My files are locked, what is this?", "ransomware_warning"),
    ("What is ransomware?", "ransomware_info"),
    ("How to remove ransomware from computer?", "ransomware_help"),
    ("Someone is demanding money for my files", "ransomware_warning"),
    
    # IDENTITY THEFT INTENT
    ("Someone used my Aadhar card fraudulently", "identity_warning"),
    ("What is identity theft?", "identity_info"),
    ("How to protect my identity online?", "identity_help"),
    ("My documents were stolen online", "identity_warning"),
    
    # CYBERBULLYING INTENT
    ("Someone is harassing me online", "cyberbullying_warning"),
    ("What is cyberbullying?", "cyberbullying_info"),
    ("How to deal with online harassment?", "cyberbullying_help"),
    ("I received threatening messages", "cyberbullying_warning"),
    
    # FRAUD INTENT
    ("I lost money in an online scam", "fraud_warning"),
    ("What is online fraud?", "fraud_info"),
    ("How to avoid online fraud?", "fraud_help"),
    ("I was scammed in a transaction", "fraud_warning"),
]

print("=" * 60)
print("TRAINING ML MODELS FOR CYBERCRIME DETECTION & CHATBOT")
print("=" * 60)

# ==========================================
# 3. TRAIN CYBERCRIME DETECTOR
# ==========================================
print("\n[1/2] Training Cybercrime Detector Model...")
print("-" * 60)

# Prepare data
X_crimes = [text for text, _ in cybercrime_training_data]
y_crimes = [label for _, label in cybercrime_training_data]

print(f"Training samples: {len(X_crimes)}")
print(f"Crime types: {set(y_crimes)}")

# Create and train pipeline with TF-IDF + Naive Bayes
crime_model_pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(max_features=1000, stop_words='english', ngram_range=(1, 2))),
    ('classifier', MultinomialNB())
])

crime_model_pipeline.fit(X_crimes, y_crimes)

# Save the model
joblib.dump(crime_model_pipeline, 'crime_detection_model.pkl')
print("✓ Cybercrime Detection Model trained and saved!")

# Test on a sample
test_complaint = "Someone sent me a fake bank link asking for OTP"
prediction = crime_model_pipeline.predict([test_complaint])[0]
confidence = max(crime_model_pipeline.predict_proba([test_complaint])[0])
print(f"  Test: '{test_complaint}'")
print(f"  Predicted: {prediction} (confidence: {confidence:.2%})")

# ==========================================
# 4. TRAIN CHATBOT INTENT CLASSIFIER
# ==========================================
print("\n[2/2] Training Chatbot Intent Classifier...")
print("-" * 60)

# Prepare data
X_intents = [text for text, _ in chatbot_training_data]
y_intents = [label for _, label in chatbot_training_data]

print(f"Training samples: {len(X_intents)}")
print(f"Intent types: {set(y_intents)}")

# Create and train pipeline with TF-IDF + Naive Bayes
chatbot_model_pipeline = Pipeline([
    ('tfidf', TfidfVectorizer(max_features=500, stop_words='english', ngram_range=(1, 2))),
    ('classifier', MultinomialNB())
])

chatbot_model_pipeline.fit(X_intents, y_intents)

# Save the model
joblib.dump(chatbot_model_pipeline, 'chatbot_intent_model.pkl')
print("✓ Chatbot Intent Classifier trained and saved!")

# Test on a sample
test_message = "My account was hacked"
prediction = chatbot_model_pipeline.predict([test_message])[0]
confidence = max(chatbot_model_pipeline.predict_proba([test_message])[0])
print(f"  Test: '{test_message}'")
print(f"  Predicted Intent: {prediction} (confidence: {confidence:.2%})")

print("\n" + "=" * 60)
print("✓ ALL MODELS TRAINED AND SAVED SUCCESSFULLY!")
print("=" * 60)
print("\nGenerated Files:")
print("  1. crime_detection_model.pkl")
print("  2. chatbot_intent_model.pkl")
print("\nYou can now use these models in app.py!")
