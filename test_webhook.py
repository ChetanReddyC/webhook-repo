"""
Test script to simulate GitHub webhook events.
Run this to test the webhook receiver without actual GitHub events.

Usage:
    python test_webhook.py
"""
import requests
from datetime import datetime, timezone

BASE_URL = "http://localhost:5000/webhook/receiver"


def test_push():
    """Simulate a PUSH event."""
    payload = {
        "after": "abc123def456",
        "ref": "refs/heads/main",
        "pusher": {"name": "TestUser"}
    }
    headers = {"X-GitHub-Event": "push", "Content-Type": "application/json"}
    
    response = requests.post(BASE_URL, json=payload, headers=headers)
    print(f"PUSH: {response.status_code} - {response.json()}")


def test_pull_request():
    """Simulate a PULL_REQUEST event."""
    payload = {
        "action": "opened",
        "pull_request": {
            "id": 12345,
            "user": {"login": "TestDev"},
            "head": {"ref": "feature/new-feature"},
            "base": {"ref": "main"}
        }
    }
    headers = {"X-GitHub-Event": "pull_request", "Content-Type": "application/json"}
    
    response = requests.post(BASE_URL, json=payload, headers=headers)
    print(f"PULL_REQUEST: {response.status_code} - {response.json()}")


def test_merge():
    """Simulate a MERGE event (PR closed + merged)."""
    payload = {
        "action": "closed",
        "pull_request": {
            "id": 12346,
            "merged": True,
            "merged_by": {"login": "SeniorDev"},
            "head": {"ref": "feature/awesome-feature"},
            "base": {"ref": "main"}
        }
    }
    headers = {"X-GitHub-Event": "pull_request", "Content-Type": "application/json"}
    
    response = requests.post(BASE_URL, json=payload, headers=headers)
    print(f"MERGE: {response.status_code} - {response.json()}")


def test_get_events():
    """Fetch all events from the API."""
    response = requests.get("http://localhost:5000/webhook/events")
    print(f"\nGET /events: {response.status_code}")
    for event in response.json():
        print(f"  - [{event['action']}] {event['author']} -> {event['to_branch']}")


if __name__ == "__main__":
    print("Testing GitHub Webhook Receiver...\n")
    
    test_push()
    test_pull_request()
    test_merge()
    test_get_events()
    
    print("\nDone! Check http://localhost:5000 to see the UI.")
