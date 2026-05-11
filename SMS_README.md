# Football AI SMS Predictions & Results

Complete SMS integration for sending football predictions and match results directly to your phone.

## Features

✅ **Send Predictions via SMS**
- Real-time match predictions
- Confidence scores and probabilities
- Betting recommendations

✅ **Send Match Results via SMS**
- Final scores
- Prediction accuracy
- Result confirmations

✅ **Multi-SMS Provider Support**
- Twilio (primary)
- Generic HTTP API (any SMS service)
- Demo mode (console logging)

✅ **Phone Number: 0741685628**
- Your configured recipient number

---

## Quick Start

### 1. Run SMS Predictions Script

```bash
# Send predictions to your phone
python send_predictions_sms.py
```

### 2. Use Python API

```python
from app.services.sms_service import get_sms_service

sms_service = get_sms_service()

# Send prediction
prediction_data = {
    'match_info': {'home_team': 'Man Utd', 'away_team': 'Liverpool'},
    'predictions': {'ensemble': {'prediction': 'HOME_WIN', 'confidence': 60}},
    'recommended_bet': {'action': 'BET'}
}

success, msg_id = sms_service.send_prediction_sms('0741685628', prediction_data)
```

### 3. Use REST API

```bash
# Send predictions to phone
curl -X POST http://localhost:8000/api/expert-predictions/send-sms \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "0741685628",
    "num_predictions": 3,
    "include_results": true
  }'

# Send results to phone
curl -X POST http://localhost:8000/api/expert-predictions/send-results-sms?phone_number=0741685628
```

---

## Setup SMS Service

### Option A: Twilio (Recommended)

#### 1. Create Twilio Account
- Visit https://www.twilio.com
- Sign up for free trial ($15 free credit)
- Verify your number

#### 2. Get Credentials
- Account SID
- Auth Token
- Twilio Phone Number (e.g., +16175551234)

#### 3. Set Environment Variables

**Option 1: `.env` file**
```bash
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_PHONE_NUMBER=+16175551234
```

**Option 2: Command line**
```bash
export TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
export TWILIO_AUTH_TOKEN=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
export TWILIO_PHONE_NUMBER=+16175551234
```

#### 4. Verify Recipient Number
For Twilio trial accounts, verify your phone number first:
1. In Twilio console, add verified caller IDs
2. Add +267 country code to Botswana number: +2670741685628

#### 5. Test Connection
```bash
python -c "from app.services.sms_service import get_sms_service; print('✅ SMS Service Ready')"
```

---

### Option B: Generic SMS API

Use any SMS provider with HTTP API (AWS SNS, Vonage, Bandwidth, etc.)

#### 1. Set Environment Variables

```bash
SMS_API_URL=https://api.sms-provider.com/send
SMS_API_KEY=your_api_key_here
```

#### 2. API Expectations
- **Endpoint**: `POST {SMS_API_URL}`
- **Headers**: `Authorization: Bearer {SMS_API_KEY}`
- **Body**: 
  ```json
  {
    "phone": "0741685628",
    "message": "Your prediction..."
  }
  ```
- **Success**: Status 200 or 201

---

## SMS Message Format

### Prediction SMS
```
🎯 MATCH PREDICTION
Man United vs Liverpool

Prediction: HOME_WIN
Confidence: 60%

Home Win: 60.0%
Draw: -5.0%
Away Win: 45.0%

Bet Recommendation: BET
```

### Result SMS
```
📊 MATCH RESULT
Man United 2 - 1 Liverpool

Predicted: HOME_WIN
Actual: HOME_WIN
✅ CORRECT
```

---

## Demo Mode

If no SMS service is configured, the system runs in **DEMO MODE**:

```bash
python send_predictions_sms.py
# Output: [SMS DEMO] To: 0741685628
#         [SMS DEMO] Body: ...
```

This is useful for:
- Testing without real SMS costs
- Development and debugging
- Preview message format

---

## Code Examples

### Send Single Prediction

```python
from app.services.sms_service import get_sms_service
from app.services.prediction_service import PredictionService
from app.database import SessionLocal
from app.models import Match, Team

db = SessionLocal()
match = db.query(Match).first()

# Get prediction
pred_service = PredictionService()
prediction = pred_service.predict_match(match.match_id)

# Send SMS
home_team = db.query(Team).filter(Team.team_id == match.home_team_id).first()
away_team = db.query(Team).filter(Team.team_id == match.away_team_id).first()

sms_data = {
    'match_info': {
        'home_team': home_team.name,
        'away_team': away_team.name
    },
    'predictions': prediction['predictions'],
    'recommended_bet': prediction.get('recommended_bet', {})
}

sms = get_sms_service()
success, msg_id = sms.send_prediction_sms('0741685628', sms_data)
print(f"SMS sent: {success}")
```

### Send Bulk Predictions

```python
from app.services.sms_service import get_sms_service

sms = get_sms_service()

phone_numbers = ['0741685628', '0712345678']
predictions = [pred1_data, pred2_data]

results = sms.send_bulk_predictions(phone_numbers, predictions)
for phone, result in results.items():
    print(f"{phone}: {result['success']}")
```

### Send Results

```python
from app.services.sms_service import get_sms_service

result_data = {
    'match_info': {'home_team': 'Man Utd', 'away_team': 'Liverpool'},
    'final_score_home': 2,
    'final_score_away': 1,
    'final_result': 'HOME_WIN',
    'prediction': 'HOME_WIN',
    'was_correct': True
}

sms = get_sms_service()
success, msg_id = sms.send_result_sms('0741685628', result_data)
```

---

## Troubleshooting

### "No SMS service configured" Warning

**Solution**: Set up Twilio or generic SMS API (see Setup section above)

### SMS Not Sending

**Check:**
1. SMS service configured with valid credentials
2. Phone number has country code (+267 for Botswana)
3. Twilio account verified (trial accounts need verified numbers)
4. Network connectivity

**Test:**
```bash
python SMS_SETUP.py  # Show configuration status
```

### Invalid Phone Number

**Solution**: Ensure phone number format:
- With country code: `+2670741685628`
- Or just number: `0741685628` (auto-adds +267)

### Rate Limiting

**Solution**: Add delay between SMS sends:
```python
import time
for prediction in predictions:
    sms_service.send_prediction_sms(phone, prediction)
    time.sleep(2)  # 2 second delay
```

---

## API Reference

### SMS Service Methods

#### `send_prediction_sms(phone_number: str, prediction_data: dict) -> tuple`
- **Returns**: (success: bool, message_id: str)
- **Params**:
  - `phone_number`: Recipient phone number
  - `prediction_data`: Dictionary with match info and prediction

#### `send_result_sms(phone_number: str, result_data: dict) -> tuple`
- **Returns**: (success: bool, message_id: str)
- **Params**:
  - `phone_number`: Recipient phone number
  - `result_data`: Dictionary with match info and result

#### `send_bulk_predictions(phone_numbers: list, predictions: list) -> dict`
- **Returns**: Dictionary of results by phone number
- **Params**:
  - `phone_numbers`: List of phone numbers
  - `predictions`: List of prediction data dictionaries

---

## REST API Endpoints

### POST `/api/expert-predictions/send-sms`
Send predictions via SMS

**Request:**
```json
{
  "phone_number": "0741685628",
  "match_id": null,
  "num_predictions": 3,
  "include_results": true
}
```

**Response:**
```json
{
  "status": "success",
  "phone_number": "0741685628",
  "predictions_sent": 3,
  "message": "Sent 3 predictions to 0741685628"
}
```

### POST `/api/expert-predictions/send-results-sms?phone_number=0741685628`
Send match results via SMS

**Response:**
```json
{
  "status": "success",
  "phone_number": "0741685628",
  "results_sent": 2,
  "message": "Sent 2 results to 0741685628"
}
```

---

## Files

- `app/services/sms_service.py` - SMS service implementation
- `send_predictions_sms.py` - Script to send predictions
- `SMS_SETUP.py` - Configuration guide
- `app/api/expert_predictions.py` - REST API endpoints

---

## Costs

### Twilio
- Free trial: $15 credit
- SMS rates: ~$0.0075 per SMS (varies by country)
- For 3 predictions/day = ~$0.68/month

### Other Providers
- AWS SNS: ~$0.0645 per SMS (US)
- Vonage: ~$0.05 per SMS
- Check your provider's pricing

---

## Next Steps

1. ✅ Set up Twilio or SMS API
2. ✅ Configure environment variables
3. ✅ Run `python send_predictions_sms.py`
4. ✅ Receive predictions on 0741685628
5. ✅ Integrate with cron/scheduler for automatic SMS

---

## Support

For issues or questions:
1. Check SMS_SETUP.py for configuration
2. Run diagnostic: `python SMS_SETUP.py`
3. Check logs: `python -c "import logging; logging.basicConfig(level=logging.DEBUG)"`
4. Review example code above

---

Happy predicting! 🎯📱
