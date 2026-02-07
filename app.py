from flask import Flask, request, jsonify
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# This is your verification token - you create this yourself
VERIFY_TOKEN = os.getenv('VERIFY_TOKEN', 'my_secret_verify_token_12345')
PAGE_ACCESS_TOKEN = os.getenv('PAGE_ACCESS_TOKEN')

@app.route('/')
def home():
    return "Messenger Bot is running!"

@app.route('/webhook', methods=['GET'])
def verify_webhook():
    """
    Facebook will call this to verify your webhook.
    This happens when you first set up the webhook.
    """
    # Get parameters from the request
    mode = request.args.get('hub.mode')
    token = request.args.get('hub.verify_token')
    challenge = request.args.get('hub.challenge')
    
    # Check if a token and mode were sent
    if mode and token:
        # Check the mode and token sent are correct
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            # Respond with 200 OK and challenge token from the request
            print('WEBHOOK_VERIFIED')
            return challenge, 200
        else:
            # Responds with '403 Forbidden' if verify tokens do not match
            return 'Forbidden', 403
    
    return 'Bad Request', 400

@app.route('/webhook', methods=['POST'])
def webhook():
    """
    This receives messages from Facebook Messenger
    """
    data = request.get_json()
    
    print('Received webhook:', data)
    
    # Make sure this is a page subscription
    if data.get('object') == 'page':
        # Iterate over each entry (there may be multiple if batched)
        for entry in data.get('entry', []):
            # Get the webhook event
            webhook_event = entry.get('messaging', [{}])[0]
            print('Webhook event:', webhook_event)
            
            # Get the sender ID
            sender_id = webhook_event.get('sender', {}).get('id')
            
            # Check if this is a message event
            if webhook_event.get('message'):
                handle_message(sender_id, webhook_event['message'])
        
        # Return a '200 OK' response to all events
        return 'EVENT_RECEIVED', 200
    else:
        # Return a '404 Not Found' if event is not from a page subscription
        return 'Not Found', 404

def handle_message(sender_id, message):
    """
    Handle incoming messages
    For now, we'll just print them
    """
    message_text = message.get('text', '')
    print(f'Message from {sender_id}: {message_text}')
    
    # We'll add the AI response logic here later
    # For now, let's send a simple echo response
    send_message(sender_id, f"You said: {message_text}")

def send_message(recipient_id, message_text):
    """
    Send a text message back to the user
    """
    import requests
    
    url = f'https://graph.facebook.com/v18.0/me/messages'
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    params = {
        'access_token': PAGE_ACCESS_TOKEN
    }
    
    data = {
        'recipient': {'id': recipient_id},
        'message': {'text': message_text}
    }
    
    response = requests.post(url, headers=headers, params=params, json=data)
    
    if response.status_code != 200:
        print(f'Error sending message: {response.text}')
    
    return response

if __name__ == '__main__':
    app.run(debug=True, port=5000)
