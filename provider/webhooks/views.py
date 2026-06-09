import json
from pathlib import Path
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .tasks import send_webhook_task

try:
    import requests
except Exception:
    requests = None


CLIENTS_FILE = Path(__file__).resolve().parent / 'clients.json'


def load_clients():
    if CLIENTS_FILE.exists():
        try:
            return json.loads(CLIENTS_FILE.read_text(encoding='utf-8'))
        except Exception:
            return {}
    return {}


def save_clients(data):
    CLIENTS_FILE.write_text(json.dumps(data, indent=2), encoding='utf-8')


@csrf_exempt
def receive(request):
    """Generic receiver for incoming webhooks (for debugging)."""
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)

    body = request.body
    try:
        payload = json.loads(body.decode('utf-8')) if body else None
    except Exception:
        payload = body.decode('utf-8', errors='replace')

    print('Received webhook (provider receive):', payload)
    return JsonResponse({'received': True, 'payload': payload})


@csrf_exempt
def register_client(request):
    """Register a client callback URL for notifications.

    Expects JSON: {"client_id": "id", "callback_url": "https://.../webhook/"}
    """
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'detail': 'Invalid JSON'}, status=400)

    client_id = data.get('client_id')
    callback = data.get('callback_url')
    if not client_id or not callback:
        return JsonResponse({'detail': 'client_id and callback_url required'}, status=400)

    clients = load_clients()
    clients[client_id] = callback
    save_clients(clients)
    print(f'Registered client {client_id} -> {callback}')
    return JsonResponse({'registered': True, 'client_id': client_id, 'callback_url': callback})


@csrf_exempt
def trigger_change(request):
    """Trigger a change for a client and notify its callback.

    Expects JSON: {"client_id": "id", "change": { ... }}
    """
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'detail': 'Invalid JSON'}, status=400)

    client_id = data.get('client_id')
    change = data.get('change', {})
    if not client_id:
        return JsonResponse({'detail': 'client_id required'}, status=400)

    clients = load_clients()
    callback = clients.get(client_id)
    if not callback:
        return JsonResponse({'detail': 'callback not registered for client'}, status=404)

    payload = {'client_id': client_id, 'change': change}

    # Enqueue webhook send via Celery task
    try:
        result = send_webhook_task.delay(callback, payload)
    except Exception as exc:
        print('Error enqueuing webhook task:', exc)
        return JsonResponse({'enqueued': False, 'error': str(exc)}, status=500)

    return JsonResponse({'enqueued': True, 'task_id': result.id})

