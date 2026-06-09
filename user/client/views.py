import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

try:
    import requests
except Exception:
    requests = None


@csrf_exempt
def register_callback(request):
    """Register this user's webhook URL with the provider.

    Expects JSON: {"provider_url": "http://localhost:8000", "client_id": "my-id"}
    The view builds its own callback URL from the incoming request and sends it to the provider.
    """
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'detail': 'Invalid JSON'}, status=400)

    provider_url = data.get('provider_url')
    client_id = data.get('client_id')
    if not provider_url or not client_id:
        return JsonResponse({'detail': 'provider_url and client_id required'}, status=400)

    callback_url = request.build_absolute_uri('/webhook/')

    payload = {'client_id': client_id, 'callback_url': callback_url}
    target = provider_url.rstrip('/') + '/webhook/register/'

    try:
        if requests:
            resp = requests.post(target, json=payload, timeout=10)
            return JsonResponse({'status': resp.status_code, 'response': resp.json()})
        else:
            from urllib.request import Request, urlopen
            req = Request(target, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
            with urlopen(req, timeout=10) as r:
                text = r.read().decode('utf-8')
                return JsonResponse({'status': r.getcode(), 'response': json.loads(text)})
    except Exception as exc:
        return JsonResponse({'error': str(exc)}, status=500)


@csrf_exempt
def make_change(request):
    """Ask provider to apply a change for this client so the provider will notify the callback.

    Expects JSON: {"provider_url": "http://localhost:8000", "client_id": "my-id", "change": {...}}
    """
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
    except Exception:
        return JsonResponse({'detail': 'Invalid JSON'}, status=400)

    provider_url = data.get('provider_url')
    client_id = data.get('client_id')
    change = data.get('change', {})
    if not provider_url or not client_id:
        return JsonResponse({'detail': 'provider_url and client_id required'}, status=400)

    payload = {'client_id': client_id, 'change': change}
    target = provider_url.rstrip('/') + '/webhook/trigger/'

    try:
        if requests:
            resp = requests.post(target, json=payload, timeout=10)
            return JsonResponse({'status': resp.status_code, 'response': resp.json()})
        else:
            from urllib.request import Request, urlopen
            req = Request(target, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
            with urlopen(req, timeout=10) as r:
                text = r.read().decode('utf-8')
                return JsonResponse({'status': r.getcode(), 'response': json.loads(text)})
    except Exception as exc:
        return JsonResponse({'error': str(exc)}, status=500)


@csrf_exempt
def webhook(request):
    """Endpoint the provider will POST notifications to."""
    if request.method != 'POST':
        return JsonResponse({'detail': 'Method not allowed'}, status=405)

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        payload = request.body.decode('utf-8', errors='replace')

    print('User received notification:', payload)
    return JsonResponse({'received': True, 'payload': payload})
