import sentry_sdk
from sentry_sdk.integrations.celery import CeleryIntegration
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_obj = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "name": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_obj)

handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.root.addHandler(handler)
logging.root.setLevel(logging.INFO)
sentry_sdk.init(
    dsn="your_sentry_dsn",
    integrations=[CeleryIntegration()],
    traces_sample_rate=1.0,
)