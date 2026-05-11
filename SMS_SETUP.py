#!/usr/bin/env python
"""SMS Configuration Setup Guide"""

import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_twilio():
    """Setup Twilio SMS service"""
    print("\n" + "=" * 60)
    print("TWILIO SMS SERVICE SETUP")
    print("=" * 60)
    print("""
1. Sign up at: https://www.twilio.com
2. Get your Account SID and Auth Token from the console
3. Get a Twilio phone number (e.g., +1234567890)
4. Set environment variables:

   export TWILIO_ACCOUNT_SID="your_account_sid"
   export TWILIO_AUTH_TOKEN="your_auth_token"
   export TWILIO_PHONE_NUMBER="+1234567890"

5. Or add to .env file:
   TWILIO_ACCOUNT_SID=your_account_sid
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_PHONE_NUMBER=+1234567890
    """)

def setup_generic_sms_api():
    """Setup generic SMS API"""
    print("\n" + "=" * 60)
    print("GENERIC SMS API SERVICE SETUP")
    print("=" * 60)
    print("""
1. Use any SMS service provider (e.g., AWS SNS, Vonage, etc.)
2. Set environment variables:

   export SMS_API_URL="https://api.example.com/sms"
   export SMS_API_KEY="your_api_key"

3. Or add to .env file:
   SMS_API_URL=https://api.example.com/sms
   SMS_API_KEY=your_api_key

Expected API format:
  - Method: POST
  - Headers: Authorization: Bearer {SMS_API_KEY}
  - Body: {"phone": "0741685628", "message": "Your prediction..."}
  - Response: Success returns 200/201 status code
    """)

def show_usage():
    """Show how to send SMS predictions"""
    print("\n" + "=" * 60)
    print("SENDING PREDICTIONS VIA SMS")
    print("=" * 60)
    print("""
1. Run the SMS predictions script:
   python send_predictions_sms.py

2. Or use programmatically:
   
   from app.services.sms_service import get_sms_service
   
   sms_service = get_sms_service()
   
   # Send prediction
   prediction_data = {
       'match_info': {'home_team': 'Team A', 'away_team': 'Team B'},
       'predictions': {...},
       'recommended_bet': {...}
   }
   success, msg_id = sms_service.send_prediction_sms(
       phone_number='0741685628',
       prediction_data=prediction_data
   )
   
   # Send result
   result_data = {
       'match_info': {...},
       'final_score_home': 2,
       'final_score_away': 1,
       'was_correct': True
   }
   success, msg_id = sms_service.send_result_sms(
       phone_number='0741685628',
       result_data=result_data
   )

3. Or integrate with predictions API:
   
   POST /api/predictions/send-sms
   {
       "phone_number": "0741685628",
       "match_id": 123,
       "send_results": true
   }
    """)

def show_demo_mode():
    """Explain demo mode"""
    print("\n" + "=" * 60)
    print("DEMO MODE")
    print("=" * 60)
    print("""
If no SMS service is configured, the system runs in DEMO MODE:
- SMS messages are logged to console
- Useful for testing without actual SMS service
- Just configure SMS service when ready to send real SMSs

Current status:
""")
    
    twilio_sid = os.getenv('TWILIO_ACCOUNT_SID')
    sms_api = os.getenv('SMS_API_URL')
    
    if twilio_sid:
        print("✅ Twilio configured")
    elif sms_api:
        print("✅ Generic SMS API configured")
    else:
        print("⚠️ No SMS service configured (DEMO MODE)")

if __name__ == "__main__":
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║        Football AI: SMS Configuration Guide            ║")
    print("╚" + "=" * 58 + "╝")
    
    setup_twilio()
    setup_generic_sms_api()
    show_usage()
    show_demo_mode()
    
    print("\n" + "=" * 60)
    print("For more info, check the SMS service documentation")
    print("=" * 60)
