import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from core.models import User

USERS = [
    {"username": "admin", "account_id": "6173209", "password": "7674", "role": "admin", "is_superuser": True, "is_staff": True},
    {"username": "u1", "account_id": "5720680", "password": "7674"},
    {"username": "u2", "account_id": "6024598", "password": "7674"},
    {"username": "u3", "account_id": "9354788", "password": "7674"},
    {"username": "u4", "account_id": "6215231", "password": "7674"},
    {"username": "u5", "account_id": None, "password": "7674"},
]


def create_or_update(userinfo):
    username = userinfo["username"]
    account_id = userinfo.get("account_id")
    password = userinfo.get("password", "7674")
    role = userinfo.get("role", "visitor")
    is_superuser = userinfo.get("is_superuser", False)
    is_staff = userinfo.get("is_staff", False)

    try:
        u = User.objects.filter(username=username).first()
        if u:
            changed = False
            if account_id and u.account_id != account_id:
                u.account_id = account_id
                changed = True
            if u.role != role:
                u.role = role
                changed = True
            if changed:
                u.save()
                print(f"UPDATED {username}")
            else:
                print(f"EXISTS {username}")
        else:
            # create user
            email = f"{username}@solar.com"
            if is_superuser:
                u = User.objects.create_superuser(username=username, email=email, password=password, role=role)
                u.is_staff = is_staff
                if account_id:
                    u.account_id = account_id
                u.save()
                print(f"CREATED_SUPERUSER {username}")
            else:
                u = User.objects.create_user(username=username, email=email, password=password, role=role)
                if account_id:
                    u.account_id = account_id
                    u.save()
                print(f"CREATED_USER {username}")
    except Exception as e:
        print(f"ERROR {username}: {e}")


if __name__ == '__main__':
    for info in USERS:
        create_or_update(info)
