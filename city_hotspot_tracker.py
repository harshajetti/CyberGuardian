"""
City Hotspot Tracking System
Monitors and updates cybercrime patterns by geographic location
Provides analytics on city-level crime trends and emerging hotspots
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from collections import defaultdict, Counter
import statistics

class CityHotspotTracker:
    def __init__(self):
        self.data_dir = "hotspot_data"
        self.city_data_dir = os.path.join(self.data_dir, "cities")
        self.logs_dir = "update_logs"
        
        # Create directories
        os.makedirs(self.city_data_dir, exist_ok=True)
        os.makedirs(self.logs_dir, exist_ok=True)
        
        self.city_hotspots_file = os.path.join(self.city_data_dir, "hotspots.json")
        self.city_trends_file = os.path.join(self.city_data_dir, "trends.json")
        self.city_complaints_file = os.path.join(self.city_data_dir, "complaints_by_city.json")
        self.city_update_log = os.path.join(self.logs_dir, "city_updates.log")
        
        # Initialize files if they don't exist
        self._initialize_files()
    
    def _initialize_files(self):
        """Initialize city tracking files"""
        if not os.path.exists(self.city_hotspots_file):
            with open(self.city_hotspots_file, 'w') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.city_trends_file):
            with open(self.city_trends_file, 'w') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.city_complaints_file):
            with open(self.city_complaints_file, 'w') as f:
                json.dump({}, f)
    
    def log_city_complaint(self, city, state, crime_type, complaint_text, confidence=0.95):
        """Log a complaint with city/state information"""
        if not city or not state:
            return False
        
        # Normalize city and state names
        city = city.strip().title()
        state = state.strip().upper()
        location_key = f"{city}, {state}"
        
        timestamp = datetime.now().isoformat()
        
        # Load current complaints
        with open(self.city_complaints_file, 'r') as f:
            complaints = json.load(f)
        
        # Initialize city if not exists
        if location_key not in complaints:
            complaints[location_key] = []
        
        # Add complaint
        complaints[location_key].append({
            'timestamp': timestamp,
            'crime_type': crime_type,
            'complaint_text': complaint_text,
            'confidence': confidence
        })
        
        # Save
        with open(self.city_complaints_file, 'w') as f:
            json.dump(complaints, f, indent=2)
        
        # Update hotspots
        self._update_city_hotspots(location_key, crime_type)
        
        return True
    
    def _update_city_hotspots(self, location_key, crime_type):
        """Update hotspot status for a city"""
        with open(self.city_hotspots_file, 'r') as f:
            hotspots = json.load(f)
        
        if location_key not in hotspots:
            hotspots[location_key] = {
                'crime_counts': defaultdict(int),
                'total_complaints': 0,
                'last_updated': datetime.now().isoformat(),
                'risk_level': 'LOW',  # LOW, MEDIUM, HIGH, CRITICAL
                'emerging': False
            }
        
        # Update counts
        if 'crime_counts' not in hotspots[location_key]:
            hotspots[location_key]['crime_counts'] = {}
        
        if crime_type not in hotspots[location_key]['crime_counts']:
            hotspots[location_key]['crime_counts'][crime_type] = 0
        
        hotspots[location_key]['crime_counts'][crime_type] += 1
        hotspots[location_key]['total_complaints'] = sum(hotspots[location_key]['crime_counts'].values())
        hotspots[location_key]['last_updated'] = datetime.now().isoformat()
        
        # Calculate risk level
        total = hotspots[location_key]['total_complaints']
        if total >= 50:
            hotspots[location_key]['risk_level'] = 'CRITICAL'
        elif total >= 20:
            hotspots[location_key]['risk_level'] = 'HIGH'
        elif total >= 5:
            hotspots[location_key]['risk_level'] = 'MEDIUM'
        else:
            hotspots[location_key]['risk_level'] = 'LOW'
        
        # Convert defaultdict to regular dict for JSON
        for city in hotspots:
            if isinstance(hotspots[city]['crime_counts'], defaultdict):
                hotspots[city]['crime_counts'] = dict(hotspots[city]['crime_counts'])
        
        with open(self.city_hotspots_file, 'w') as f:
            json.dump(hotspots, f, indent=2)
    
    def get_city_hotspots(self, sort_by='risk', limit=None):
        """Get all city hotspots with optional sorting"""
        with open(self.city_hotspots_file, 'r') as f:
            hotspots = json.load(f)
        
        # Convert to list for sorting
        cities_list = []
        for city, data in hotspots.items():
            cities_list.append({
                'city': city,
                **data
            })
        
        # Sort by specified criterion
        risk_order = {'CRITICAL': 0, 'HIGH': 1, 'MEDIUM': 2, 'LOW': 3}
        
        if sort_by == 'risk':
            cities_list.sort(key=lambda x: (risk_order[x['risk_level']], -x['total_complaints']))
        elif sort_by == 'complaints':
            cities_list.sort(key=lambda x: -x['total_complaints'])
        elif sort_by == 'recent':
            cities_list.sort(key=lambda x: x['last_updated'], reverse=True)
        
        if limit:
            cities_list = cities_list[:limit]
        
        return cities_list
    
    def identify_emerging_hotspots(self, threshold_days=7):
        """Identify emerging hotspots (rapid increase in complaints)"""
        with open(self.city_complaints_file, 'r') as f:
            complaints = json.load(f)
        
        emerging = []
        now = datetime.now()
        threshold_date = now - timedelta(days=threshold_days)
        
        for city, complaint_list in complaints.items():
            # Count recent complaints
            recent_count = 0
            for complaint in complaint_list:
                complaint_date = datetime.fromisoformat(complaint['timestamp'])
                if complaint_date >= threshold_date:
                    recent_count += 1
            
            # If significant increase recently
            if recent_count >= 5:  # At least 5 in past week
                emerging.append({
                    'city': city,
                    'recent_complaints': recent_count,
                    'alert_level': 'EMERGING' if recent_count >= 5 else 'WATCH'
                })
        
        return sorted(emerging, key=lambda x: -x['recent_complaints'])
    
    def get_city_crime_breakdown(self, city):
        """Get crime type breakdown for a specific city"""
        with open(self.city_hotspots_file, 'r') as f:
            hotspots = json.load(f)
        
        if city not in hotspots:
            return None
        
        return {
            'city': city,
            'crime_breakdown': hotspots[city]['crime_counts'],
            'total': hotspots[city]['total_complaints'],
            'risk_level': hotspots[city]['risk_level']
        }
    
    def get_state_summary(self, state):
        """Get summary of all cities in a state"""
        with open(self.city_hotspots_file, 'r') as f:
            hotspots = json.load(f)
        
        state_cities = {}
        for city, data in hotspots.items():
            if city.endswith(f", {state}"):
                state_cities[city] = data
        
        if not state_cities:
            return None
        
        # Calculate state statistics
        total_complaints = sum(city['total_complaints'] for city in state_cities.values())
        avg_complaints = statistics.mean([city['total_complaints'] for city in state_cities.values()])
        critical_cities = sum(1 for city in state_cities.values() if city['risk_level'] == 'CRITICAL')
        high_cities = sum(1 for city in state_cities.values() if city['risk_level'] == 'HIGH')
        
        return {
            'state': state,
            'cities': state_cities,
            'total_complaints': total_complaints,
            'average_per_city': round(avg_complaints, 2),
            'critical_cities': critical_cities,
            'high_risk_cities': high_cities,
            'total_cities_tracked': len(state_cities)
        }
    
    def generate_city_report(self):
        """Generate comprehensive city hotspot report"""
        print("\n" + "="*70)
        print("🌍 CITY CYBERCRIME HOTSPOT REPORT")
        print("="*70)
        
        hotspots = self.get_city_hotspots(sort_by='risk', limit=20)
        
        if not hotspots:
            print("\n⚠️  No city hotspot data yet.")
            return
        
        print(f"\n📍 TOP 20 HOTSPOT CITIES (By Risk Level)")
        print("-" * 70)
        
        for i, city_data in enumerate(hotspots, 1):
            risk_emoji = {
                'CRITICAL': '🔴',
                'HIGH': '🟠',
                'MEDIUM': '🟡',
                'LOW': '🟢'
            }.get(city_data['risk_level'], '⚪')
            
            print(f"\n{i:2}. {risk_emoji} {city_data['city']:30} [{city_data['risk_level']}]")
            print(f"    Total Complaints: {city_data['total_complaints']}")
            
            # Show top 3 crime types
            crimes = city_data['crime_counts']
            top_crimes = sorted(crimes.items(), key=lambda x: -x[1])[:3]
            print(f"    Top Crimes: {', '.join([f'{crime}({count})' for crime, count in top_crimes])}")
            print(f"    Last Updated: {city_data['last_updated'][:10]}")
        
        # Show emerging hotspots
        print("\n" + "="*70)
        print("⚡ EMERGING HOTSPOTS (Rapid Increase)")
        print("-" * 70)
        
        emerging = self.identify_emerging_hotspots(threshold_days=7)
        if emerging:
            for hotspot in emerging[:5]:
                print(f"  ⬆️  {hotspot['city']:35} ({hotspot['recent_complaints']} in past week)")
        else:
            print("  ✓ No emerging hotspots detected")
        
        # State-wise summary
        print("\n" + "="*70)
        print("📊 STATE-WISE SUMMARY")
        print("-" * 70)
        
        states = set()
        for city_data in hotspots:
            if ',' in city_data['city']:
                state = city_data['city'].split(',')[1].strip()
                states.add(state)
        
        for state in sorted(states):
            state_summary = self.get_state_summary(state)
            if state_summary:
                print(f"\n{state:20} | Cities: {state_summary['total_cities_tracked']:2} | "
                      f"Total: {state_summary['total_complaints']:3} | "
                      f"🔴 Critical: {state_summary['critical_cities']} | "
                      f"🟠 High: {state_summary['high_risk_cities']}")
    
    def log_update(self, action, details=""):
        """Log city hotspot updates"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {action} | {details}\n"
        
        with open(self.city_update_log, 'a') as f:
            f.write(log_entry)
        
        print(log_entry.strip())
    
    def export_city_data(self, format='json'):
        """Export city hotspot data for map/visualization"""
        with open(self.city_hotspots_file, 'r') as f:
            hotspots = json.load(f)
        
        if format == 'json':
            # Format for JSON export
            export_data = {
                'generated_at': datetime.now().isoformat(),
                'total_cities': len(hotspots),
                'cities': hotspots
            }
            
            export_file = os.path.join(self.city_data_dir, 'export.json')
            with open(export_file, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            return export_file
        
        elif format == 'csv':
            # Format for CSV export (for maps/dashboards)
            import csv
            
            export_file = os.path.join(self.city_data_dir, 'hotspots.csv')
            with open(export_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['City', 'State', 'Total_Complaints', 'Risk_Level', 'Last_Updated', 'Top_Crime'])
                
                for city, data in hotspots.items():
                    if ',' in city:
                        city_name, state = city.split(',', 1)
                        state = state.strip()
                        top_crime = max(data['crime_counts'].items(), key=lambda x: x[1])[0]
                        writer.writerow([
                            city_name.strip(),
                            state,
                            data['total_complaints'],
                            data['risk_level'],
                            data['last_updated'][:10],
                            top_crime
                        ])
            
            return export_file
        
        return None
    
    def reset_city_data(self):
        """Reset all city hotspot data (use with caution)"""
        for file in [self.city_hotspots_file, self.city_trends_file, self.city_complaints_file]:
            with open(file, 'w') as f:
                json.dump({}, f)
        
        self.log_update("RESET", "City hotspot data cleared")
        print("✓ City hotspot data reset")
    
    def get_statistics(self):
        """Get overall city statistics"""
        with open(self.city_hotspots_file, 'r') as f:
            hotspots = json.load(f)
        
        with open(self.city_complaints_file, 'r') as f:
            complaints = json.load(f)
        
        if not hotspots:
            return None
        
        total_complaints = sum(city['total_complaints'] for city in hotspots.values())
        risk_levels = Counter(city['risk_level'] for city in hotspots.values())
        
        # Find top crime type overall
        all_crimes = defaultdict(int)
        for city in hotspots.values():
            for crime, count in city['crime_counts'].items():
                all_crimes[crime] += count
        
        return {
            'total_cities': len(hotspots),
            'total_complaints': total_complaints,
            'average_per_city': round(total_complaints / len(hotspots), 2),
            'risk_distribution': dict(risk_levels),
            'top_crime_type': max(all_crimes.items(), key=lambda x: x[1])[0] if all_crimes else None,
            'top_crime_count': max(all_crimes.values()) if all_crimes else 0
        }


# ==========================================
# INTERACTIVE MENU
# ==========================================
def main():
    tracker = CityHotspotTracker()
    
    print("\n" + "="*70)
    print("🌍 CITY HOTSPOT TRACKING SYSTEM")
    print("="*70)
    
    while True:
        print("\n📌 MENU:")
        print("1. View city hotspot report")
        print("2. Search specific city")
        print("3. Get state summary")
        print("4. View emerging hotspots")
        print("5. Export city data (JSON/CSV)")
        print("6. Add test complaint with city")
        print("7. View statistics")
        print("8. Reset city data (CAUTION!)")
        print("9. Exit")
        
        choice = input("\nSelect option (1-9): ").strip()
        
        if choice == '1':
            tracker.generate_city_report()
        
        elif choice == '2':
            city = input("\nEnter city name: ").strip()
            result = tracker.get_city_crime_breakdown(city)
            
            if result:
                print(f"\n📍 {result['city']}")
                print(f"   Total Complaints: {result['total']}")
                print(f"   Risk Level: {result['risk_level']}")
                print(f"   Crime Breakdown:")
                for crime, count in result['crime_breakdown'].items():
                    print(f"     • {crime}: {count}")
            else:
                print(f"City '{city}' not found in hotspots")
        
        elif choice == '3':
            state = input("\nEnter state code (e.g., CA, NY, TX): ").strip().upper()
            result = tracker.get_state_summary(state)
            
            if result:
                print(f"\n📊 {result['state']} STATE SUMMARY")
                print(f"   Total Cities: {result['total_cities_tracked']}")
                print(f"   Total Complaints: {result['total_complaints']}")
                print(f"   Average per City: {result['average_per_city']}")
                print(f"   Critical Cities: {result['critical_cities']}")
                print(f"   High-Risk Cities: {result['high_risk_cities']}")
            else:
                print(f"No data for state '{state}'")
        
        elif choice == '4':
            emerging = tracker.identify_emerging_hotspots()
            
            if emerging:
                print("\n⚡ EMERGING HOTSPOTS (Past 7 Days)")
                for hotspot in emerging[:10]:
                    print(f"  {hotspot['city']:35} ({hotspot['recent_complaints']} complaints)")
            else:
                print("No emerging hotspots detected")
        
        elif choice == '5':
            format_choice = input("\nExport format (json/csv): ").strip().lower()
            if format_choice in ['json', 'csv']:
                file = tracker.export_city_data(format=format_choice)
                print(f"✓ Exported to: {file}")
            else:
                print("Invalid format")
        
        elif choice == '6':
            city = input("City name: ").strip()
            state = input("State code: ").strip()
            crime = input("Crime type: ").strip()
            complaint = input("Complaint (brief): ").strip()
            
            tracker.log_city_complaint(city, state, crime, complaint)
            tracker.log_update("ADD_CITY_COMPLAINT", f"{city}, {state} - {crime}")
            print("✓ Complaint logged!")
        
        elif choice == '7':
            stats = tracker.get_statistics()
            if stats:
                print("\n📈 CITY STATISTICS")
                for key, value in stats.items():
                    print(f"  {key}: {value}")
            else:
                print("No statistics available yet")
        
        elif choice == '8':
            confirm = input("⚠️  This will delete all city data. Continue? (yes/no): ").strip().lower()
            if confirm == 'yes':
                tracker.reset_city_data()
            else:
                print("Cancelled")
        
        elif choice == '9':
            print("\n✓ Exiting... City hotspots ready for updates!")
            break
        
        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
