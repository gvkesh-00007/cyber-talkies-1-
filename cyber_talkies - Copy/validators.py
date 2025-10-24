import re

class InputValidator:
    
    @staticmethod
    def validate_phone(phone):
        """Validate Indian phone number (10 digits, starts with 6-9)"""
        pattern = r'^[6-9]\d{9}$'
        return bool(re.match(pattern, phone))
    
    @staticmethod
    def validate_ifsc(ifsc_code):
        """Validate IFSC code format"""
        pattern = r'^[A-Z]{4}0[A-Z0-9]{6}$'
        return bool(re.match(pattern, ifsc_code.upper()))
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return bool(re.match(pattern, email))
    
    @staticmethod
    def validate_transaction_id(trans_id):
        """Basic transaction ID validation (alphanumeric, 10-20 chars)"""
        return len(trans_id) >= 10 and len(trans_id) <= 20 and trans_id.isalnum()
    
    @staticmethod
    def validate_bank_account(account):
        """Validate bank account number (9-18 digits)"""
        return account.isdigit() and 9 <= len(account) <= 18
    
    @staticmethod
    def validate_aadhaar(aadhaar):
        """Validate Aadhaar number (12 digits)"""
        return aadhaar.isdigit() and len(aadhaar) == 12
