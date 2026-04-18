# City Hotspot System - Quick Start Guide

## What's New?

Your CyberGuardian AI now has a **City Hotspot Tracking System** that monitors cybercrime patterns by geographic location.

---

## Core Features Implemented

### 1. **Automatic City-Based Complaint Logging**
When users submit complaints WITH city/state info:
```json
{
  "user_name": "John Doe",
  "complaint_text": "Got phishing email",
  "city": "Mumbai",    // NEW
  "state": "MH"        // NEW
}
```
→ Automatically tracked and categorized by location

### 2. **Automatic Risk Assessment**
Each city gets a risk level based on complaint volume:
- **GREEN** (LOW): 1-4 complaints
- **YELLOW** (MEDIUM): 5-19 complaints  
- **ORANGE** (HIGH): 20-49 complaints
- **RED** (CRITICAL): 50+ complaints

### 3. **Emerging Hotspot Detection**
Identifies cities with rapid increases in complaints over past 7 days:
- Monitors complaint volume changes
- Alerts on sudden spikes
- Helps identify new crime trends

### 4. **State-Level Analytics**
Analyze crime patterns across entire states:
- Total complaints per state
- Average per city
- Risk distribution
- Critical city count

---

## How to Use

### Option 1: Interactive Manager

```bash
python city_hotspot_tracker.py
```

Menu:
```
1. View city hotspot report        (Top 20 cities by risk)
2. Search specific city             (Details for one city)
3. Get state summary                (All cities in a state)
4. View emerging hotspots           (Cities with rapid increases)
5. Export city data                 (JSON/CSV for maps)
6. Add test complaint               (For testing)
7. View statistics                  (Overall summary)
8. Reset city data                  (Start fresh)
9. Exit
```

### Option 2: REST API

Get data programmatically:

```bash
# Get top 20 cities by risk
curl http://localhost:5000/api/city-hotspots?limit=20&sort=risk

# Get specific city details
curl http://localhost:5000/api/city/Mumbai,MH

# Get state summary
curl http://localhost:5000/api/state/MH

# Get emerging hotspots
curl http://localhost:5000/api/emerging-hotspots?days=7

# Get overall statistics
curl http://localhost:5000/api/city-statistics

# Export for visualization
curl http://localhost:5000/api/export-city-data?format=json
```

### Option 3: Automatic Logging

Complaints submitted through the form with city/state are automatically logged:
```
[CITY_TRACKER] Logged complaint from Mumbai, MH
```

---

## Integration with Your App

### 1. Update Form (if not already done)

Add these fields to your complaint form in `templates/index.html`:

```html
<div class="form-row">
  <div class="form-group col-md-6">
    <label>City</label>
    <input type="text" id="city" class="form-control" placeholder="e.g., Mumbai" />
  </div>
  <div class="form-group col-md-6">
    <label>State</label>
    <input type="text" id="state" class="form-control" placeholder="e.g., MH" />
  </div>
</div>
```

### 2. Include in Form Submission

JavaScript already updated to send city/state in `/submit-complaint` request.

### 3. Backend Automatically Logs

`app.py` now calls:
```python
if city_tracker and city and state:
    city_tracker.log_city_complaint(city, state, crime_type, complaint_text)
```

---

## Data Files Created

```
hotspot_data/
└── cities/
    ├── hotspots.json              # City risk levels (updates in real-time)
    ├── complaints_by_city.json    # All complaints by location
    ├── trends.json                # Historical trends
    └── export.json                # For map visualization (exported on request)

update_logs/
└── city_updates.log               # Audit trail of all city tracking events
```

---

## Sample Output

### View All Hotspots
```
TOP 20 HOTSPOT CITIES (By Risk Level)

1. Mumbai, MH          [CRITICAL - 45 complaints]
   Top Crimes: Phishing(18), Hacking(15), Online Fraud(12)
   Last Updated: 2026-04-18

2. Delhi, DL          [HIGH - 28 complaints]
   Top Crimes: Hacking(12), Phishing(10), Cyberbullying(6)
   Last Updated: 2026-04-18

EMERGING HOTSPOTS (Past 7 Days)
  Bangalore, KA  (8 complaints)
  Pune, MH       (6 complaints)
  Hyderabad, TG  (5 complaints)
```

### State Summary
```
MH STATE SUMMARY
  Total Cities: 5
  Total Complaints: 78
  Average per City: 15.6
  Critical Cities: 1
  High-Risk Cities: 2
```

---

## Deployment Verification

Run pre-deployment check:
```bash
python pre_deploy_check.py
```

Should show:
```
[OK] City Hotspot Tracker
[OK] City Hotspot Tracker Check...
  [OK] city_hotspot_tracker.py        - City tracker script
  [OK] hotspot_data/cities            - City data directory
```

---

## Weekly Monitoring Workflow

### Daily (5 min)
```bash
python city_hotspot_tracker.py
Select: 1 (View report)
```
Look for new CRITICAL cities.

### Weekly (10 min)
```bash
python city_hotspot_tracker.py
Select: 4 (Emerging hotspots)
Select: 7 (Statistics)
```
Analyze trends and patterns.

### Monthly (15 min)
```bash
python city_hotspot_tracker.py
Select: 5 (Export data)
```
Update maps and dashboards.

---

## Customization Options

### Change Risk Thresholds

Edit in `city_hotspot_tracker.py`, `_update_city_hotspots()` method:
```python
if total >= 100:          # Was 50
    risk_level = 'CRITICAL'
elif total >= 30:         # Was 20
    risk_level = 'HIGH'
```

### Change Emerging Hotspot Threshold

When checking emerging hotspots:
```bash
python city_hotspot_tracker.py
Select: 4
# Change default from 5 recent complaints
```

### Add New Crime Type Tracking

Complaints are automatically categorized by detected crime type.
The system automatically updates with new crime types found in complaints.

---

## Integration Examples

### Display Top 5 Cities on Dashboard

```python
from city_hotspot_tracker import CityHotspotTracker

tracker = CityHotspotTracker()
top_cities = tracker.get_city_hotspots(sort_by='risk', limit=5)

for city in top_cities:
    print(f"{city['city']}: {city['total_complaints']} complaints [{city['risk_level']}]")
```

### Get Alerts for Critical Cities

```python
hotspots = tracker.get_city_hotspots(sort_by='risk')
critical = [h for h in hotspots if h['risk_level'] == 'CRITICAL']

for city in critical:
    send_alert(f"CRITICAL: {city['city']} has {city['total_complaints']} complaints")
```

### Export Data for Visualization

```bash
python city_hotspot_tracker.py
Select: 5
Choose: json or csv
# File saved to hotspot_data/cities/
```

---

## Files Modified/Created

### Created:
- **city_hotspot_tracker.py** - Main city tracking system
- **CITY_HOTSPOT_GUIDE.md** - Comprehensive guide (you're reading it)
- **City hotspot routes in app.py** - 6 new REST API endpoints

### Modified:
- **app.py**
  - Added CityHotspotTracker import and initialization
  - Added 6 new `/api/*` routes
  - Updated submit_complaint() to log city data
  
- **pre_deploy_check.py**
  - Added city hotspot system verification
  - Now checks for city_hotspot_tracker.py and hotspot_data/cities/

---

## API Reference

### GET /api/city-hotspots
Get all city hotspots with sorting/limiting

**Parameters:**
- `limit` (default: 20) - Number of cities to return
- `sort` (default: risk) - Sort by: risk, complaints, recent

**Response:**
```json
{
  "success": true,
  "hotspots": [
    {
      "city": "Mumbai, MH",
      "total_complaints": 45,
      "risk_level": "CRITICAL",
      "crime_counts": {"Phishing": 18, "Hacking": 15}
    }
  ],
  "count": 20
}
```

### GET /api/city/{city_name}
Get crime breakdown for specific city

### GET /api/state/{state_code}
Get state-level summary

### GET /api/emerging-hotspots
Get cities with rapid complaint increases

**Parameters:**
- `days` (default: 7) - Time window in days

### GET /api/city-statistics
Get overall statistics across all cities

### GET /api/export-city-data
Export data for visualization

**Parameters:**
- `format` (default: json) - json or csv

---

## Troubleshooting

**Q: Cities not showing up?**
A: Make sure complaints include city and state fields in the form submission.

**Q: "No statistics available" error?**
A: Submit at least one complaint with city/state info first.

**Q: Want to start fresh?**
A: `python city_hotspot_tracker.py` → Option 8 → Reset

**Q: Export not working?**
A: Check that `hotspot_data/cities/` directory has write permissions.

---

## Next Steps

1. **Deploy** your app with city hotspot system active
2. **Collect** complaints with city information
3. **Monitor** using: `python city_hotspot_tracker.py`
4. **Export** monthly for dashboards/maps
5. **Alert** users in critical cities
6. **Track** trends over time

---

## Summary

Your hotspot system now:
- [x] Tracks crimes by city/state
- [x] Automatically assesses risk levels
- [x] Identifies emerging hotspots
- [x] Provides state-level analytics
- [x] Exports data for visualization
- [x] Includes REST API for integrations
- [x] Logs all updates for audit trail

**Status: READY FOR DEPLOYMENT**

Run: `python pre_deploy_check.py` to verify everything is working.

---

Version: CyberGuardian AI v2.0  
City Hotspot System v1.0  
Last Updated: April 18, 2026
