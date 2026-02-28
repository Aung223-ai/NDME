from django.db.models import Q
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from .models import Message


def site_brand(request):
    return {}


def chat_nav_state(request):
    if not request.user.is_authenticated:
        return {'has_unread_chat': False}

    seen_at = None
    seen_at_raw = request.session.get('chat_last_seen_at')
    if seen_at_raw:
        parsed = parse_datetime(seen_at_raw)
        if parsed is not None:
            seen_at = parsed if timezone.is_aware(parsed) else timezone.make_aware(parsed, timezone.get_current_timezone())

    qs = Message.objects.filter(
        Q(conversation__user1=request.user) | Q(conversation__user2=request.user)
    ).exclude(sender=request.user)

    if seen_at is not None:
        qs = qs.filter(timestamp__gt=seen_at)

    return {'has_unread_chat': qs.exists()}
