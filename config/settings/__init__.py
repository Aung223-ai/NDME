import os

_env = os.getenv("DJANGO_ENV", "development").strip().lower()

if _env in {"prod", "production"}:
    from .prod import *  # noqa: F401,F403
else:
    from .dev import *  # noqa: F401,F403

