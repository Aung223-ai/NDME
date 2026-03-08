import os
import random
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import User

targets = {
    'admin': '6173209',
    'u1': '5720680',
    'u2': '6024598',
    'u3': '9354788',
    'u4': '6215231',
}

# Helper to generate a unique temporary 7-digit id not used by any user
def gen_temp_id():
    while True:
        t = str(random.randint(1000000, 9999999))
        if not User.objects.filter(account_id=t).exists() and t not in targets.values():
            return t

# Build reverse lookup of current holders
current = {u.account_id: u.username for u in User.objects.filter(username__in=list(targets.keys()) + ['u5'])}
print('CURRENT:', current)

# For each target username, ensure their desired id is free (move current holder to temp if needed)
for username, desired in targets.items():
    try:
        # If someone else holds the desired id, move them to temp
        holder_qs = User.objects.filter(account_id=desired).exclude(username=username)
        if holder_qs.exists():
            holder = holder_qs.first()
            temp_id = gen_temp_id()
            print('Temporarily moving', holder.username, 'from', desired, 'to', temp_id)
            holder.account_id = temp_id
            holder.save()
        # Now set desired id to the target user
        user = User.objects.get(username=username)
        print('Setting', username, '->', desired)
        user.account_id = desired
        user.save()
    except Exception as e:
        print('ERROR processing', username, e)

# Finally, ensure u5 has an auto-generated id
try:
    u5 = User.objects.get(username='u5')
    u5.account_id = None
    u5.save()
    print('SET u5', u5.account_id)
except Exception as e:
    print('ERROR setting u5', e)

# Show final mapping
qs = User.objects.filter(username__in=['admin','u1','u2','u3','u4','u5']).values('username','account_id')
print(list(qs))
