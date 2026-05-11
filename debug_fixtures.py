#!/usr/bin/env python
import json
from app.services.mcp_client import MCPClient
from datetime import datetime, timedelta

apifootball = MCPClient('apifootball')
today = datetime.now().date()
date_to = (today + timedelta(days=3)).isoformat()

result = apifootball.call_tool('get_fixtures', {
    'date_from': today.isoformat(),
    'date_to': date_to
})
data = json.loads(result[0]) if result else {}
fixtures = data.get('fixtures', [])

upcoming = [f for f in fixtures if f.get('status') in ('NS', 'TBD', 'SCHEDULED')]
if upcoming:
    print("=== FIRST UPCOMING FIXTURE ===")
    print(json.dumps(upcoming[0], indent=2))
else:
    print("No upcoming fixtures found")