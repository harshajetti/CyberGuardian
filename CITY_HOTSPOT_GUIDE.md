# 🗺️ City Hotspot Tracking System - Complete Guide

## Overview

The **City Hotspot Tracking System** monitors cybercrime patterns by geographic location, allowing you to:
- 📊 Track which cities have the most cybercrimes
- 📈 Identify emerging hotspots (rapid increases)
- 🚨 Monitor risk levels by location
- 📍 Analyze crime type distribution by city
- 🔄 Update hotspots regularly as new data comes in

---

## Quick Start

### 1️⃣ Interactive Management

```bash
python city_hotspot_tracker.py
```

Menu Options:
```
1. View city hotspot report
2. Search specific city
3. Get state summary
4. View emerging hotspots
5. Export city data (JSON/CSV)
6. Add test complaint with city
7. View statistics
8. Reset city data
9. Exit
```

### 2️⃣ Automatic Logging

When users submit complaints with city/state information:
```json
{
  "user_name": "John Doe",
  "user_email": "john@example.com",
  "complaint_text": "Got phishing email",
  "city": "Mumbai",        // NEW
  "state": "MH",          // NEW
  "detected_crimes": ["Phishing"]
}
```

Automatically logged to: `hotspot_data/cities/complaints_by_city.json`

### 3️⃣ API Endpoints

**Get All Hotspots:**
```
GET /api/city-hotspots?limit=20&sort=risk
```

Response:
```json
{
  "success": true,
  "hotspots": [
    {
      "city": "Mumbai, MH",
      "total_complaints": 45,
      "risk_level": "CRITICAL",
      "crime_counts": {
        "Phishing": 18,
        "Hacking": 15,
        "Online Fraud": 12
      },
      "emerging": false
    }
  ]
}
```

**Get Specific City:**
```
GET /api/city/Mumbai, MH
```

**Get State Summary:**
```
GET /api/state/MH
```

**Get Emerging Hotspots:**
```
GET /api/emerging-hotspots?days=7
```

**Get Statistics:**
```
GET /api/city-statistics
```

**Export Data:**
```
GET /api/export-city-data?format=json
```

---

## Data Structure

### 📁 Files Created

```
hotspot_data/
└── cities/
    ├── hotspots.json           # Current risk levels by city
    ├── complaints_by_city.json # All complaints by location
    ├── trends.json             # Historical trends
    └── export.json             # For map visualization
```

### 🔥 hotspots.json
```json
{
  "Mumbai, MH": {
    "crime_counts": {
      "Phishing": 18,
      "Hacking": 15,
      "Online Fraud": 12
    },
    "total_complaints": 45,
    "risk_level": "CRITICAL",
    "last_updated": "2026-04-18T14:30:00",
    "emerging": false
  },
  "Delhi, DL": {
    "crime_counts": {
      "Cyberbullying": 8,
      "Identity Theft": 5
    },
    "total_complaints": 13,
    "risk_level": "MEDIUM",
    "last_updated": "2026-04-18T10:15:00",
    "emerging": true
  }
}
```

### 📋 complaints_by_city.json
```json
{
  "Mumbai, MH": [
    {
      "timestamp": "2026-04-18T14:22:30",
      "crime_type": "Phishing",
      "complaint_text": "Got fake bank link",
      "confidence": 0.95
    }
  ]
}
```

---

## Risk Levels

Risk levels are automatically calculated based on complaint count:

| Level | Complaints | Icon | Action |
|-------|-----------|------|--------|
| LOW | 1-4 | 🟢 | Monitor |
| MEDIUM | 5-19 | 🟡 | Investigate |
| HIGH | 20-49 | 🟠 | Alert Users |
| CRITICAL | 50+ | 🔴 | Emergency Response |

---

## Interactive Menu Guide

### Option 1: View City Hotspot Report

Displays:
- Top 20 cities by risk level
- Crime type breakdown per city
- Last update timestamp
- Emerging hotspots (rapid increase)
- State-wise summary

Example Output:
```
🌍 CITY CYBERCRIME HOTSPOT REPORT
================================================================

📍 TOP 20 HOTSPOT CITIES (By Risk Level)

 1. 🔴 Mumbai, MH             [CRITICAL]
    Total Complaints: 45
    Top Crimes: Phishing(18), Hacking(15), Online Fraud(12)
    Last Updated: 2026-04-18

 2. 🟠 Delhi, DL              [HIGH]
    Total Complaints: 28
    Top Crimes: Hacking(12), Phishing(10), Cyberbullying(6)
    Last Updated: 2026-04-18
```

### Option 2: Search Specific City

```
Enter city name: Mumbai, MH

📍 Mumbai, MH
   Total Complaints: 45
   Risk Level: CRITICAL
   Crime Breakdown:
     • Phishing: 18
     • Hacking: 15
     • Online Fraud: 12
```

### Option 3: Get State Summary

```
Enter state code: MH

📊 MH STATE SUMMARY
   Total Cities: 5
   Total Complaints: 78
   Average per City: 15.6
   Critical Cities: 1
   High-Risk Cities: 2
```

### Option 4: View Emerging Hotspots

```
⚡ EMERGING HOTSPOTS (Past 7 Days)
  Bangalore, KA (8 complaints)
  Pune, MH (6 complaints)
  Hyderabad, TG (5 complaints)
```

### Option 5: Export Data

Export for maps/dashboards:
```
Format: json
✓ Exported to: hotspot_data/cities/export.json

Format: csv
✓ Exported to: hotspot_data/cities/hotspots.csv
```

---

## Automated Logging in Flask App

When users submit complaints, the app automatically logs location data:

```python
# app.py - submit_complaint route
if city_tracker and city and state:
    city_tracker.log_city_complaint(city, state, primary_crime, complaint_text, 0.95)
    print(f"[CITY_TRACKER] Logged complaint from {city}, {state}")
```

**Requirements in Frontend Form:**
```html
<input type="text" id="city" name="city" placeholder="e.g., Mumbai" />
<input type="text" id="state" name="state" placeholder="e.g., MH" />
```

---

## Integrating with Frontend

### Add Location Fields to Form

In `templates/index.html`, add to complaint form:

```html
<div class="form-group">
  <label>City *</label>
  <input type="text" id="city" class="form-control" placeholder="e.g., Mumbai" required />
</div>

<div class="form-group">
  <label>State *</label>
  <input type="text" id="state" class="form-control" placeholder="e.g., MH" required />
</div>
```

### Send Location in Complaint

```javascript
const formData = {
  user_name: document.getElementById('userName').value,
  user_email: document.getElementById('userEmail').value,
  complaint_text: document.getElementById('complaintText').value,
  city: document.getElementById('city').value,  // NEW
  state: document.getElementById('state').value // NEW
};

fetch('/submit-complaint', {
  method: 'POST',
  body: JSON.stringify(formData)
})
```

---

## Regular Update Workflow

### Daily Check
```bash
python city_hotspot_tracker.py
Select: 1 (View report)
```
Monitor for emerging hotspots and critical cities.

### Weekly Analysis
```bash
python city_hotspot_tracker.py
Select: 4 (Emerging hotspots)
Select: 7 (Statistics)
```
Analyze trends and dispatch alerts.

### Monthly Update
```bash
python city_hotspot_tracker.py
Select: 5 (Export data)
```
Update maps and dashboards with latest data.

---

## API Usage Examples

### Get Top 10 Critical Cities
```bash
curl "http://localhost:5000/api/city-hotspots?limit=10&sort=risk"
```

### Monitor Emerging Hotspots
```bash
curl "http://localhost:5000/api/emerging-hotspots?days=7"
```

### Check Mumbai Crime Breakdown
```bash
curl "http://localhost:5000/api/city/Mumbai,%20MH"
```

### Get Maharashtra State Summary
```bash
curl "http://localhost:5000/api/state/MH"
```

### Export for Map Visualization
```bash
curl "http://localhost:5000/api/export-city-data?format=json"
```

---

## Creating a City-Based Map Dashboard

### Using Exported CSV

The exported CSV can be used with mapping tools:
```
City,State,Total_Complaints,Risk_Level,Last_Updated,Top_Crime
Mumbai,MH,45,CRITICAL,2026-04-18,Phishing
Delhi,DL,28,HIGH,2026-04-18,Hacking
Bangalore,KA,18,MEDIUM,2026-04-18,Online Fraud
```

### Using JSON for Web Visualization

Export JSON and use with mapping libraries (Google Maps, Leaflet):
```javascript
// Fetch city hotspots
fetch('/api/city-hotspots?limit=50')
  .then(r => r.json())
  .then(data => {
    // Add markers to map
    data.hotspots.forEach(hotspot => {
      // Get coordinates for city
      // Add marker with color based on risk_level
      // 🔴 CRITICAL, 🟠 HIGH, 🟡 MEDIUM, 🟢 LOW
    });
  });
```

---

## Monitoring Script

Create `monitor_cities.py`:
```python
from city_hotspot_tracker import CityHotspotTracker

tracker = CityHotspotTracker()

# Get critical cities
hotspots = tracker.get_city_hotspots(sort_by='risk', limit=5)
for city in hotspots:
    if city['risk_level'] == 'CRITICAL':
        print(f"🚨 ALERT: {city['city']} has {city['total_complaints']} complaints!")

# Check emerging
emerging = tracker.identify_emerging_hotspots(threshold_days=3)
for hotspot in emerging:
    print(f"⬆️  EMERGING: {hotspot['city']} - {hotspot['recent_complaints']} new complaints")
```

Run daily via cron:
```bash
0 9 * * * cd /app && python monitor_cities.py
```

---

## Troubleshooting

### Problem: Cities not being logged
**Solution:** Check that form includes city and state fields
```bash
grep -r "city\|state" templates/index.html
```

### Problem: No hotspots showing
**Solution:** Submit test complaints
```bash
python city_hotspot_tracker.py
Select: 6 (Add test complaint)
```

### Problem: Export not working
**Solution:** Check file permissions
```bash
ls -la hotspot_data/cities/
chmod 755 hotspot_data/cities/
```

---

## Summary

**What you have:**
- ✅ City-level complaint tracking
- ✅ Automatic risk assessment
- ✅ Emerging hotspot detection
- ✅ State summaries
- ✅ Data export for visualization
- ✅ REST API for integrations

**What to do:**
1. Add city/state fields to form (or use existing ones)
2. Run `python city_hotspot_tracker.py` for management
3. Check `/api/city-hotspots` for current hotspots
4. Monitor emerging trends weekly
5. Update maps monthly

---

**Version:** CyberGuardian AI v2.0  
**Status:** Ready for Deployment  
**Last Updated:** April 18, 2026
