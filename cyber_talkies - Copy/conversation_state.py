import json

class ConversationState:
    """Manages conversation flow based on your workflow diagram"""
    
    # Define all states according to your workflow
    STATES = {
        'start': 'greeting',
        'greeting': 'ask_money_loss',
        'ask_money_loss': 'route_choice',
        'route_choice': 'handle_route',
        'collect_name': 'validate_name',
        'collect_phone': 'validate_phone',
        'collect_address': 'validate_address',
        'collect_id_proof': 'validate_id_proof',
        'collect_description': 'validate_description',
        'collect_num_transactions': 'validate_num_transactions',
        'collect_transaction_sender': 'validate_transaction_sender',
        'collect_transaction_receiver': 'validate_transaction_receiver',
        'collect_ifsc': 'validate_ifsc',
        'collect_timestamp': 'validate_timestamp',
        'ask_suspect_info': 'handle_suspect_choice',
        'collect_suspect_name': 'validate_suspect_name',
        'collect_suspect_social': 'validate_suspect_social',
        'collect_suspect_phone': 'validate_suspect_phone',
        'collect_suspect_email': 'validate_suspect_email',
        'collect_suspect_bank': 'validate_suspect_bank',
        'collect_suspect_website': 'validate_suspect_website',
        'collect_suspect_other': 'validate_suspect_other',
        'generate_pdf': 'show_pdf',
        'ask_changes': 'handle_changes',
        'edit_section': 'handle_edit',
        'complete': 'send_confirmation'
    }
    
    def __init__(self, db):
        self.db = db
    
    def get_user_state(self, phone_number):
        """Get current state and data for user"""
        state, temp_data = self.db.get_session(phone_number)
        return state, json.loads(temp_data)
    
    def update_user_state(self, phone_number, new_state, data):
        """Update user state and temporary data"""
        self.db.update_session(phone_number, new_state, data)
    
    def process_message(self, phone_number, message, validator):
        """Process incoming message based on current state"""
        current_state, data = self.get_user_state(phone_number)
        
        # State handlers based on your workflow
        if current_state == 'start':
            response = "Hello! 👋 Welcome to Cyber Complaint Bot.\n\nHave you experienced a money loss due to a cyber crime?\n\nReply:\n1️⃣ - Yes, I want to register a complaint\n2️⃣ - No, I want to track my complaint"
            self.update_user_state(phone_number, 'ask_money_loss', data)
            return response
        
        elif current_state == 'ask_money_loss':
            if message.strip() == '1':
                response = "Let's start the complaint registration process.\n\n📝 *PERSONAL INFORMATION*\n\nPlease provide your full name:"
                self.update_user_state(phone_number, 'collect_name', data)
            elif message.strip() == '2':
                response = "To track your complaint, please visit:\n🔗 https://cybercrime.gov.in/\n\nYou can check your complaint status on the National Cyber Crime Reporting Portal (NCRP)."
                self.update_user_state(phone_number, 'start', {})
            else:
                response = "Please reply with either:\n1️⃣ - Register complaint\n2️⃣ - Track complaint"
            return response
        
        elif current_state == 'collect_name':
            if len(message.strip()) >= 2:
                data['name'] = message.strip()
                response = "Thank you!\n\nNow, please provide your phone number (10 digits):"
                self.update_user_state(phone_number, 'collect_phone', data)
            else:
                response = "Please provide a valid name (at least 2 characters):"
            return response
        
        elif current_state == 'collect_phone':
            if validator.validate_phone(message.strip()):
                data['phone_number'] = message.strip()
                response = "Great!\n\nPlease provide your complete address:"
                self.update_user_state(phone_number, 'collect_address', data)
            else:
                response = "❌ Invalid phone number. Please enter a 10-digit number starting with 6-9:"
            return response
        
        elif current_state == 'collect_address':
            if len(message.strip()) >= 10:
                data['address'] = message.strip()
                response = "Thank you!\n\nPlease upload your ID proof (Aadhaar/PAN/Driving License).\n\nYou can send the document as an image or PDF."
                self.update_user_state(phone_number, 'collect_id_proof', data)
            else:
                response = "Please provide a complete address (minimum 10 characters):"
            return response
        
        elif current_state == 'collect_description':
            if len(message.strip()) >= 20:
                data['detailed_description'] = message.strip()
                response = "📊 *EVIDENCE DETAILS*\n\nHow many transactions were made?"
                self.update_user_state(phone_number, 'collect_num_transactions', data)
            else:
                response = "Please provide a detailed description (minimum 20 characters):"
            return response
        
        elif current_state == 'collect_num_transactions':
            if message.strip().isdigit() and int(message.strip()) > 0:
                data['num_transactions'] = int(message.strip())
                response = "Please provide the Transaction ID of the sender:"
                self.update_user_state(phone_number, 'collect_transaction_sender', data)
            else:
                response = "❌ Please enter a valid number of transactions:"
            return response
        
        elif current_state == 'collect_transaction_sender':
            if validator.validate_transaction_id(message.strip()):
                data['transaction_id_sender'] = message.strip()
                response = "Please provide the Transaction ID of the receiver:"
                self.update_user_state(phone_number, 'collect_transaction_receiver', data)
            else:
                response = "❌ Invalid transaction ID. Please enter alphanumeric ID (10-20 characters):"
            return response
        
        elif current_state == 'collect_transaction_receiver':
            if validator.validate_transaction_id(message.strip()):
                data['transaction_id_receiver'] = message.strip()
                response = "Please provide the IFSC code:"
                self.update_user_state(phone_number, 'collect_ifsc', data)
            else:
                response = "❌ Invalid transaction ID. Please enter alphanumeric ID (10-20 characters):"
            return response
        
        elif current_state == 'collect_ifsc':
            if validator.validate_ifsc(message.strip()):
                data['ifsc_code'] = message.strip().upper()
                response = "Please provide the transaction timestamp (e.g., 2025-10-15 14:30:00):"
                self.update_user_state(phone_number, 'collect_timestamp', data)
            else:
                response = "❌ Invalid IFSC code. Format: 4 letters + 0 + 6 alphanumeric characters (e.g., SBIN0125620)"
            return response
        
        elif current_state == 'collect_timestamp':
            data['timestamp'] = message.strip()
            response = "🕵️ *SUSPECT INFORMATION (Optional)*\n\nDo you know any details about the suspect?\n\nReply:\n✅ - Yes\n❌ - No"
            self.update_user_state(phone_number, 'ask_suspect_info', data)
            return response
        
        elif current_state == 'ask_suspect_info':
            message_lower = message.strip().lower()
            if message_lower in ['yes', 'y', '✅']:
                response = "Please provide suspect's name (or type 'skip' if unknown):"
                self.update_user_state(phone_number, 'collect_suspect_name', data)
            else:
                # Generate PDF without suspect info
                return self._generate_and_show_pdf(phone_number, data)
            return response
        
        # Add more state handlers for suspect information collection
        # Following the same pattern...
        
        else:
            response = "Hello! Type 'start' to begin."
            self.update_user_state(phone_number, 'start', {})
            return response
    
    def _generate_and_show_pdf(self, phone_number, data):
        """Generate PDF and show to user"""
        # This will be implemented in pdf_generator.py
        response = "📄 Generating your complaint PDF...\n\nPlease wait a moment."
        self.update_user_state(phone_number, 'generate_pdf', data)
        return response
