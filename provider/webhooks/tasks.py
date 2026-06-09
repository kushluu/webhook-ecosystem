import json
from celery import shared_task
import time

try:
    import requests
except Exception:
    requests = None


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_webhook_task(self, callback_url, payload):
    """Send a webhook POST to callback_url with payload.

    Retries on failure.
    """
    try:
        if requests:
            resp = requests.post(callback_url, json=payload, timeout=10)
            resp.raise_for_status()
            return {'status': resp.status_code, 'text': resp.text}
        else:
            # fallback to urllib
            from urllib.request import Request, urlopen
            req = Request(callback_url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
            with urlopen(req, timeout=10) as r:
                text = r.read().decode('utf-8')
                return {'status': r.getcode(), 'text': text}
    except Exception as exc:
        try:
            # exponential backoff via retry
            raise self.retry(exc=exc)
        except Exception:
            # if retries exhausted, re-raise
            raise
