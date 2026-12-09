"""Alta inicial opcional. Retirar las tres variables tras crear la cuenta."""
import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import django
django.setup()
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
if os.getenv("BOOTSTRAP_ADMIN") == "true":
    username = os.environ["DJANGO_SUPERUSER_USERNAME"]
    password = os.environ["DJANGO_SUPERUSER_PASSWORD"]
    User = get_user_model()
    if not User.objects.filter(username=username).exists():
        validate_password(password)
        User.objects.create_superuser(username=username, email="", password=password)
        print("Cuenta inicial creada. Retirar variables de bootstrap.")
