from flask import Blueprint, request, jsonify
from datetime import datetime, timezone

from app.extensions import mongo

webhook = Blueprint('Webhook', __name__, url_prefix='/webhook')


@webhook.route('/receiver', methods=["POST"])
def receiver():
    """Receive GitHub webhook events and store in MongoDB."""
    data = request.json
    
    if not data:
        return {"error": "No data received"}, 400
    
    event_type = request.headers.get('X-GitHub-Event', '')
    
    event_doc = None
    
    # Handle PUSH events
    if event_type == 'push':
        event_doc = {
            "request_id": data.get("after", ""),  # Commit hash
            "author": data.get("pusher", {}).get("name", "Unknown"),
            "action": "PUSH",
            "from_branch": None,
            "to_branch": data.get("ref", "").replace("refs/heads/", ""),
            "timestamp": datetime.now(timezone.utc).strftime("%d %B %Y - %I:%M %p UTC")
        }
    
    # Handle PULL REQUEST events
    elif event_type == 'pull_request':
        pr = data.get("pull_request", {})
        action = data.get("action", "")
        
        # Check if it's a merge (PR closed + merged)
        if action == "closed" and pr.get("merged", False):
            event_doc = {
                "request_id": str(pr.get("id", "")),
                "author": pr.get("merged_by", {}).get("login", "Unknown"),
                "action": "MERGE",
                "from_branch": pr.get("head", {}).get("ref", ""),
                "to_branch": pr.get("base", {}).get("ref", ""),
                "timestamp": datetime.now(timezone.utc).strftime("%d %B %Y - %I:%M %p UTC")
            }
        # Regular PR opened/reopened
        elif action in ["opened", "reopened", "synchronize"]:
            event_doc = {
                "request_id": str(pr.get("id", "")),
                "author": pr.get("user", {}).get("login", "Unknown"),
                "action": "PULL_REQUEST",
                "from_branch": pr.get("head", {}).get("ref", ""),
                "to_branch": pr.get("base", {}).get("ref", ""),
                "timestamp": datetime.now(timezone.utc).strftime("%d %B %Y - %I:%M %p UTC")
            }
    
    # Insert into MongoDB if we have a valid event
    if event_doc:
        mongo.db.events.insert_one(event_doc)
        return {"status": "success", "action": event_doc["action"]}, 200
    
    return {"status": "ignored", "event": event_type}, 200


@webhook.route('/events', methods=["GET"])
def get_events():
    """Return latest events from MongoDB."""
    events = list(mongo.db.events.find().sort("_id", -1).limit(20))
    
    # Convert ObjectId to string for JSON serialization
    for event in events:
        event["_id"] = str(event["_id"])
    
    return jsonify(events)
