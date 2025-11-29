from flask import Flask, request, jsonify
from flask_cors import CORS
import time

app = Flask(__name__)
CORS(app) # This allows the HTML file to talk to this server

# --- AGENT MEMORY ---
threat_database = []
active_clusters = {}
decision_log = [] 
CLUSTER_THRESHOLD = 10 

def log_thought(step, message):
    timestamp = time.strftime("%H:%M:%S")
    log_entry = f"[{timestamp}] [{step}] {message}"
    print(log_entry)
    decision_log.append(log_entry)
    if len(decision_log) > 20: 
        decision_log.pop(0)

@app.route('/report_anomaly', methods=['POST'])
def handle_anomaly():
    data = request.json
    
    # 1. PERCEIVE
    location = data.get('location', 'Unknown')
    threat_type = data.get('analysis', {}).get('class', 'Unknown')
    confidence = data.get('analysis', {}).get('confidence', 0)
    
    log_thought("PERCEIVE", f"Signal received from {location}. Type: {threat_type} ({confidence})")
    
    if threat_type == 'PNEUMONIA' or threat_type == 'NOVEL':
        
        new_alert = {
            "id": len(threat_database) + 1,
            "location": location,
            "type": threat_type,
            "status": "PENDING_VALIDATION",
            "timestamp": time.strftime("%H:%M:%S")
        }
        threat_database.append(new_alert)
        log_thought("MEMORY", f"Threat logged. ID: {new_alert['id']}")
        
        # 2. ANALYZE
        if location in active_clusters:
            active_clusters[location] += 1
            log_thought("ANALYZE", f"Cluster density increasing in {location}. Count: {active_clusters[location]}")
        else:
            active_clusters[location] = 1
            log_thought("ANALYZE", f"New potential cluster tracked in {location}.")
            
        # 3. REASON & ACT
        if active_clusters[location] >= CLUSTER_THRESHOLD:
            log_thought("REASON", f"Cluster Threshold ({CLUSTER_THRESHOLD}) exceeded in {location}.")
            log_thought("ACT", f"CRITICAL: Triggering Outbreak Protocol for {location}.")
            
            # Update status autonomously
            for alert in threat_database:
                if alert['location'] == location:
                    alert['status'] = "OUTBREAK_CONFIRMED"
        else:
            log_thought("DECIDE", "Threshold not met. Continuing monitoring.")
        
        return jsonify({"status": "logged"}), 200
    
    return jsonify({"status": "ignored"}), 200

# --- RESET ENDPOINT ---
@app.route('/reset', methods=['POST'])
def reset_agent():
    global threat_database, active_clusters, decision_log
    threat_database = []
    active_clusters = {}
    decision_log = []
    log_thought("SYSTEM", "⚠️ MEMORY CLEARED. Agent reset to initial state.")
    return jsonify({"status": "reset_complete"})

# --- REPORT GENERATOR ---
@app.route('/generate_report', methods=['POST'])
def generate_report():
    data = request.json
    location = data.get('location')
    status = data.get('status')
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    
    report_text = f"""
OFFICIAL MEDLINK THREAT ADVISORY
------------------------------------------------
DATE: {timestamp}
SEVERITY: { 'CRITICAL' if status == 'OUTBREAK_CONFIRMED' else 'HIGH' }
LOCATION: {location.upper()}

SITUATION ANALYSIS:
The MedLink Autonomous Coordinator has detected a statistical anomaly 
consistent with specific threat signatures in the {location} region. 
Cluster density has exceeded safety thresholds ({CLUSTER_THRESHOLD} confirmed cases).

AGENT ACTION TAKEN:
1. Local medical units notified.
2. Global heatmap updated.
3. Quarantine protocols recommended immediately.

NEXT STEPS:
Awaiting human expert validation (Level 4 clearance).
------------------------------------------------
Generated Autonomously by MEDLINK CORE v1.0
    """
    return jsonify({"report": report_text})

@app.route('/dashboard_data', methods=['GET'])
def get_dashboard_data():
    return jsonify({
        "stats": {
            "total_threats": len(threat_database),
            "active_outbreaks": len([k for k, v in active_clusters.items() if v >= CLUSTER_THRESHOLD])
        },
        "recent_alerts": threat_database[-10:],
        "decision_log": decision_log
    })

if __name__ == '__main__':
    print("--- GLOBAL COORDINATOR AGENT ACTIVE ---")
    app.run(host='0.0.0.0', port=5000)