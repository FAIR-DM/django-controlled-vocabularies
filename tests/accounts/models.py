"""The user model, which carries django-mvp's per-person preferences."""

from django.contrib.auth.models import AbstractUser
from mvp.models import PreferencesMixin


class User(PreferencesMixin, AbstractUser):
    """A user with django-mvp's preferences field, which django-mvp requires of the user model."""
