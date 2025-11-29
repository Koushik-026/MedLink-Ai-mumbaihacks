import requests
import json
import time
import random

URL = "http://127.0.0.1:5000/report_anomaly"
LOCATIONS = ["London", "New York", "Tokyo", "Berlin", "Sydney"]
TARGET_CITY = "Mumbai"

def send_scan(location, threat_type="PNEUMONIA"):
    data = {
        "location": location,
        "analysis": {
            "class": threat_type,
            "confidence": round(random.uniform(0.85, 0.99), 2)
        }
    }
    try:
        requests.post(URL, json=data)
        print(f" -> [SENT] New Case Detected in: {location}") 
    except:
        print("Agent offline!")

print("--- GLOBAL PANDEMIC SIMULATOR (NATURAL MODE) ---")
print(f"1. Simulating random patient flow globally.")
print(f"2. An anomaly pattern is emerging in {TARGET_CITY}...")
print(f"3. Agent will trigger Alert at 10 cases.")
print("------------------------------------------------")
print("Starting in 3 seconds...")
time.sleep(3)

try:
    mumbai_count = 0
    
    while True:
        # LOGIC: 40% chance for Mumbai
        if random.random() < 0.4:
            city = TARGET_CITY
            mumbai_count += 1
        else:
            city = random.choice(LOCATIONS)
            
        send_scan(city)
        
        if city == TARGET_CITY:
            print(f"    >>> {TARGET_CITY} Count: {mumbai_count}/10")
            
        time.sleep(0.5) 

except KeyboardInterrupt:
    print("Simulation stopped.")