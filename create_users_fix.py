import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import User

mapping = {
    'admin': '6173209',
    'u1': '5720680',
    'u2': '6024598',
    'u3': '9354788',
    'u4': '6215231',
}

for uname, aid in mapping.items():
    try:
        u = User.objects.get(username=uname)
        u.account_id = aid
        u.save()
        print('SET', uname, u.account_id)
    except Exception as e:
        print('ERROR setting', uname, e)

# Force u5 to auto-generate a new account_id
try:
    u5 = User.objects.get(username='u5')
    u5.account_id = None
    u5.save()
    print('SET u5', u5.account_id)
except Exception as e:
    print('ERROR setting u5', e)
