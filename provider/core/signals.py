import json
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Product

try:
    from django_webhook.models import Webhook, WebhookTopic
except Exception:
    Webhook = None
    WebhookTopic = None

try:
    from ..webhooks.tasks import send_webhook_task
except Exception:
    # best-effort import; tasks may not be available in import time
    send_webhook_task = None


def build_payload(instance, created):
    return {
        'topic': f'{instance._meta.app_label}.{instance._meta.object_name}/' + ('create' if created else 'update'),
        'object': {
            'id': instance.id,
            'name': getattr(instance, 'name', None),
        },
        'object_type': f'{instance._meta.app_label}.{instance._meta.object_name}',
    }


@receiver(post_save, sender=Product)
def product_post_save(sender, instance, created, **kwargs):
    payload = build_payload(instance, created)

    if Webhook and WebhookTopic:
        # find topics matching this model event
        topic_name = f"{instance._meta.app_label}.{instance._meta.object_name}/" + ('create' if created else 'update')
        try:
            topic = WebhookTopic.objects.filter(name=topic_name).first()
        except Exception:
            topic = None

        if topic:
            try:
                webhooks = Webhook.objects.filter(topics=topic)
            except Exception:
                webhooks = []

            for wh in webhooks:
                url = getattr(wh, 'url', None)
                if url and send_webhook_task:
                    try:
                        send_webhook_task.delay(url, payload)
                    except Exception as exc:
                        print('product_post_save: failed to enqueue webhook:', exc)
    else:
        # fallback: no django_webhook installed — nothing to do here
        print('product_post_save:', payload)
