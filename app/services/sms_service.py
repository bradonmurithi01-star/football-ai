#!/usr/bin/env python
"""SMS Service for sending predictions and results to users"""

import requests
import logging
from typing import Dict, Tuple
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SMSService:
    """Send SMS notifications for predictions and results"""
    
    def __init__(self):
        """Initialize SMS service with environment variables"""
        # Try Twilio
        self.twilio_sid = os.getenv('TWILIO_ACCOUNT_SID')
        self.twilio_token = os.getenv('TWILIO_AUTH_TOKEN')
        self.twilio_number = os.getenv('TWILIO_PHONE_NUMBER')
        
        # Try generic SMS API
        self.sms_api_url = os.getenv('SMS_API_URL')
        self.sms_api_key = os.getenv('SMS_API_KEY')
        
        # Default to generic HTTP API if no Twilio configured
        if not (self.twilio_sid and self.twilio_token):
            if not self.sms_api_url:
                logger.warning("⚠️ No SMS service configured. Set TWILIO_* or SMS_API_* env vars")
    
    def send_prediction_sms(self, phone_number: str, prediction_data: Dict) -> Tuple[bool, str]:
        """Send prediction via SMS"""
        
        try:
            # Format prediction message
            match_info = prediction_data.get('match_info', {})
            home_team = match_info.get('home_team', 'Team A')
            away_team = match_info.get('away_team', 'Team B')
            
            predictions = prediction_data.get('predictions', {})
            pred = predictions.get('ensemble', {})
            confidence = pred.get('confidence', 0)
            prediction = pred.get('prediction', 'NO_BET')
            probs = pred.get('probabilities', {})
            
            # Create concise SMS message
            message = f"""🎯 MATCH PREDICTION
{home_team} vs {away_team}

Prediction: {prediction}
Confidence: {confidence:.0f}%

Home Win: {probs.get('home', 0):.1%}
Draw: {probs.get('draw', 0):.1%}
Away Win: {probs.get('away', 0):.1%}

Bet Recommendation: {prediction_data.get('recommended_bet', {}).get('action', 'ANALYZE')}
"""
            
            return self._send_sms(phone_number, message)
            
        except Exception as e:
            logger.error(f"Error formatting prediction SMS: {e}")
            return False, str(e)
    
    def send_result_sms(self, phone_number: str, result_data: Dict) -> Tuple[bool, str]:
        """Send match result via SMS"""
        
        try:
            match_info = result_data.get('match_info', {})
            home_team = match_info.get('home_team', 'Team A')
            away_team = match_info.get('away_team', 'Team B')
            
            home_score = result_data.get('final_score_home', 0)
            away_score = result_data.get('final_score_away', 0)
            
            prediction = result_data.get('prediction', 'N/A')
            actual = result_data.get('actual_result', 'N/A')
            was_correct = result_data.get('was_correct', False)
            
            # Create concise SMS message
            status = "✅ CORRECT" if was_correct else "❌ INCORRECT"
            
            message = f"""📊 MATCH RESULT
{home_team} {home_score} - {away_score} {away_team}

Predicted: {prediction}
Actual: {actual}
{status}
"""
            
            return self._send_sms(phone_number, message)
            
        except Exception as e:
            logger.error(f"Error formatting result SMS: {e}")
            return False, str(e)
    
    def _send_sms(self, phone_number: str, message: str) -> Tuple[bool, str]:
        """Internal method to send SMS via configured service"""
        
        logger.info(f"📱 Sending SMS to {phone_number}")
        logger.info(f"Message:\n{message}")
        
        # Try Twilio first
        if self.twilio_sid and self.twilio_token:
            return self._send_via_twilio(phone_number, message)
        
        # Try generic SMS API
        if self.sms_api_url:
            return self._send_via_api(phone_number, message)
        
        # Demo mode - just log
        logger.warning("⚠️ SMS service not configured. Message logged instead.")
        logger.info(f"[SMS DEMO] To: {phone_number}")
        logger.info(f"[SMS DEMO] Body: {message}")
        
        return True, "Demo SMS (not actually sent)"
    
    def _send_via_twilio(self, phone_number: str, message: str) -> Tuple[bool, str]:
        """Send SMS via Twilio"""
        
        try:
            from twilio.rest import Client
            
            client = Client(self.twilio_sid, self.twilio_token)
            
            # Ensure phone number has country code
            if not phone_number.startswith('+'):
                phone_number = '+267' + phone_number  # Botswana code
            
            sms = client.messages.create(
                body=message,
                from_=self.twilio_number,
                to=phone_number
            )
            
            logger.info(f"✅ SMS sent via Twilio: {sms.sid}")
            return True, sms.sid
            
        except Exception as e:
            logger.error(f"❌ Twilio error: {e}")
            return False, str(e)
    
    def _send_via_api(self, phone_number: str, message: str) -> Tuple[bool, str]:
        """Send SMS via generic HTTP API"""
        
        try:
            headers = {'Authorization': f'Bearer {self.sms_api_key}'}
            payload = {
                'phone': phone_number,
                'message': message
            }
            
            response = requests.post(
                self.sms_api_url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                logger.info(f"✅ SMS sent via API")
                return True, response.text
            else:
                logger.error(f"❌ API error: {response.status_code}")
                return False, response.text
                
        except Exception as e:
            logger.error(f"❌ API error: {e}")
            return False, str(e)
    
    def send_bulk_predictions(self, phone_numbers: list, predictions: list) -> Dict:
        """Send predictions to multiple phone numbers"""
        
        results = {}
        for phone, pred in zip(phone_numbers, predictions):
            success, msg_id = self.send_prediction_sms(phone, pred)
            results[phone] = {'success': success, 'message_id': msg_id}
        
        return results


# Singleton instance
_sms_service = None

def get_sms_service() -> SMSService:
    """Get SMS service singleton"""
    global _sms_service
    if _sms_service is None:
        _sms_service = SMSService()
    return _sms_service
