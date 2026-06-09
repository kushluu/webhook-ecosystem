import json
import argparse

try:
    import requests
except ImportError:
    requests = None


def send(url, data):
    if requests is None:
        raise RuntimeError('requests library is required; run "pip install requests"')
    resp = requests.post(url, json=data, headers={'Content-Type': 'application/json'})
    print(resp.status_code)
    print(resp.text)


def main():
    parser = argparse.ArgumentParser(description='Send a JSON webhook to a URL')
    parser.add_argument('--url', default='http://localhost:8000/webhook/', help='Webhook URL')
    parser.add_argument('--data', help='JSON string payload')
    parser.add_argument('--file', help='Path to JSON file to send')
    args = parser.parse_args()

    if args.file:
        with open(args.file, 'r', encoding='utf-8') as f:
            payload = json.load(f)
    elif args.data:
        payload = json.loads(args.data)
    else:
        payload = {'message': 'hello from user'}

    send(args.url, payload)


if __name__ == '__main__':
    main()
