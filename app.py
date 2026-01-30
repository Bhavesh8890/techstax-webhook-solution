from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from datetime import datetime
import os

app = Flask(__name__)

# MongoDB Connection
# Using a default local connection. In production, use env vars.
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
client = MongoClient(MONGO_URI)
db = client['webhookDB']
collection = db['events']

def format_timestamp(ts_str):
    """
    Parses ISO 8601 string and returns a datetime object.
    Handles 'Z' as UTC.
    """
    if not ts_str:
        return datetime.utcnow()
    try:
        # Python 3.7+ fromisoformat handles some ISO strings, but 'Z' might need replacement
        ts_str = ts_str.replace('Z', '+00:00')
        return datetime.fromisoformat(ts_str)
    except ValueError:
        return datetime.utcnow()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/events', methods=['GET'])
def get_events():
    """
    Fetch the latest events from MongoDB.
    Sorted by timestamp descending.
    """
    events = list(collection.find({}, {'_id': 0}).sort('timestamp_dt', -1).limit(50))
    # Convert datetime objects back to string for JSON serialization if needed, 
    # or just rely on the stored string timestamp. 
    # We stored a 'pretty' timestamp, but for sorting we used a datetime object.
    return jsonify(events)

@app.route('/webhook', methods=['POST'])
def webhook_receiver():
    event_type = request.headers.get('X-GitHub-Event')
    payload = request.json
    
    if not payload:
        return jsonify({'msg': 'No payload received'}), 400

    data = None

    try:
        if event_type == 'push':
            # Handle Push Event
            # Note: Github push event might have empty commits if it's a branch deletion or empty push
            head_commit = payload.get('head_commit')
            if head_commit:
                ref = payload.get('ref', '')
                to_branch = ref.split('/')[-1] if '/' in ref else ref
                
                # Format timestamp
                ts_str = head_commit.get('timestamp')
                dt = format_timestamp(ts_str)

                data = {
                    "request_id": head_commit.get('id'),
                    "author": payload.get('pusher', {}).get('name'),
                    "action": "PUSH",
                    "from_branch": None, # Push doesn't really have a 'from' in the same way, or it's local
                    "to_branch": to_branch,
                    "timestamp": dt.strftime("%d %b %Y - %I:%M %p UTC"), # Target format
                    "timestamp_dt": dt # For sorting
                }

        elif event_type == 'pull_request':
            # Handle PR Event
            action = payload.get('action')
            pr = payload.get('pull_request', {})
            
            if action == 'closed' and pr.get('merged'):
                # Handle Merge Event (Bonus)
                ts_str = pr.get('merged_at')
                dt = format_timestamp(ts_str)
                
                data = {
                    "request_id": str(pr.get('id')),
                    "author": pr.get('user', {}).get('login'),
                    "action": "MERGE",
                    "from_branch": pr.get('head', {}).get('ref'),
                    "to_branch": pr.get('base', {}).get('ref'),
                    "timestamp": dt.strftime("%d %b %Y - %I:%M %p UTC"),
                    "timestamp_dt": dt
                }
            elif action in ['opened', 'reopened', 'synchronize']:
                # Handle Standard PR Event
                ts_str = pr.get('created_at') # or updated_at
                dt = format_timestamp(ts_str)
                
                data = {
                    "request_id": str(pr.get('id')),
                    "author": pr.get('user', {}).get('login'),
                    "action": "PULL_REQUEST",
                    "from_branch": pr.get('head', {}).get('ref'),
                    "to_branch": pr.get('base', {}).get('ref'),
                    "timestamp": dt.strftime("%d %b %Y - %I:%M %p UTC"),
                    "timestamp_dt": dt
                }

        if data:
            collection.insert_one(data)
            return jsonify({'msg': 'Event stored successfully'}), 200
        else:
             # Received an event we don't care about or couldn't parse
            return jsonify({'msg': 'Event ignored'}), 200

    except Exception as e:
        print(f"Error processing webhook: {e}")
        return jsonify({'msg': 'Internal Error'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
