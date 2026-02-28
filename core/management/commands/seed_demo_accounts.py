from django.core.management.base import BaseCommand

from core.models import User


class Command(BaseCommand):
    help = "Create local demo accounts (admin + visitor) if they do not exist."

    def add_arguments(self, parser):
        parser.add_argument(
            "--password",
            default="7674",
            help="Password for demo users (default: 7674).",
        )

    def handle(self, *args, **options):
        password = options["password"]
        created_any = False

        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser(
                username="admin",
                email="admin@solar.com",
                password=password,
                role="admin",
            )
            self.stdout.write(self.style.SUCCESS("Created demo admin user: admin"))
            created_any = True

        if not User.objects.filter(username="visitor").exists():
            User.objects.create_user(
                username="visitor",
                email="visitor@solar.com",
                password=password,
                role="visitor",
            )
            self.stdout.write(self.style.SUCCESS("Created demo visitor user: visitor"))
            created_any = True

        if not created_any:
            self.stdout.write(self.style.WARNING("Demo accounts already exist."))
