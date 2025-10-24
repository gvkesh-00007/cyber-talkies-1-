import os
from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
from twilio.rest import Client
from dotenv import load_dotenv
from datetime import datetime
import json

from database import ComplaintDatabase
from validators import InputValidator
from conversation_state import ConversationState
from pdf_generator import ComplaintPDFGenerator

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('FLASK_SECRET_KEY')

# Initialize components
db = ComplaintDatabase()
validator = InputValidator()
conversation = ConversationState(db)
pdf_gen = ComplaintPDFGenerator()

# Twilio client
twilio_client = Client(
    os.getenv('TWILIO_ACCOUNT_SID'),
    os.getenv('TWILIO_AUTH_TOKEN')
)

@app.route('/whatsapp', methods=['POST'])
def whatsapp_webhook():
    """Main webhook for receiving WhatsApp messages"""
    try:
        # Get incoming message details
        incoming_msg = request.values.get('Body', '').strip()
        from_number = request.values.get('From', '')
        media_url = request.values.get('MediaUrl0', None)
        
        # Extract phone number (remove whatsapp: prefix)
        phone_number = from_number.replace('whatsapp:', '')
        
        # Handle media (ID proof uploads)
        if media_url:
            response_text = handle_media_upload(phone_number, media_url)
        else:
            # Process text message through conversation state machine
            response_text = conversation.process_message(
                phone_number, 
                incoming_msg, 
                validator
            )
        
        # Create TwiML response
        resp = MessagingResponse()
        resp.message(response_text)
        
        return str(resp)
    
    except Exception as e:
        print(f"Error: {str(e)}")
        resp = MessagingResponse()
        resp.message("Sorry, something went wrong. Please type 'start' to begin again.")
        return str(resp)

def handle_media_upload(phone_number, media_url):
    """Handle file uploads (ID proof, evidence)"""
    import requests
    from urllib.parse import urlparse
    
    # Get current state
    current_state, data = conversation.get_user_state(phone_number)
    
    if current_state == 'collect_id_proof':
        # Download and save file
        response = requests.get(media_url, auth=(
            os.getenv('TWILIO_ACCOUNT_SID'),
            os.getenv('TWILIO_AUTH_TOKEN')
        ))
        
        # Create uploads directory
        os.makedirs('uploads/id_proofs', exist_ok=True)
        
        # Save file
        filename = f"{phone_number}_{int(datetime.now().timestamp())}.jpg"
        filepath = os.path.join('uploads/id_proofs', filename)
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        data['id_proof_path'] = filepath
        
        # Move to next state
        response_text = "✅ ID proof received!\n\n📝 *EVIDENCE AND DESCRIPTION*\n\nPlease provide a detailed description of the incident (minimum 20 characters):"
        conversation.update_user_state(phone_number, 'collect_description', data)
        
        return response_text
    
    return "Please upload files when requested."

def send_sms_notification(phone_number, complaint_id):
    """Send SMS with complaint ID"""
    try:
        message = twilio_client.messages.create(
            body=f"✅ Your cyber crime complaint has been registered successfully!\n\nComplaint ID: {complaint_id}\n\nYour complaint ID will be shared via SMS within 15 minutes.\n\nFor updates, visit: https://cybercrime.gov.in",
            from_=os.getenv('TWILIO_WHATSAPP_NUMBER'),
            to=f'whatsapp:{phone_number}'
        )
        return message.sid
    except Exception as e:
        print(f"SMS Error: {str(e)}")
        return None

@app.route('/status', methods=['POST'])
def message_status():
    """Webhook for message delivery status"""
    message_sid = request.values.get('MessageSid')
    message_status = request.values.get('MessageStatus')
    print(f"Message {message_sid} status: {message_status}")
    return '', 200

@app.route('/')
def home():
    """Health check endpoint"""
    return "WhatsApp Cyber Complaint Bot is running! 🚀"

if __name__ == '__main__':
    # Run Flask app
    app.run(debug=True, port=5000)
