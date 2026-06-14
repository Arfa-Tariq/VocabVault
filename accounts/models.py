"""
accounts/models.py
------------------
Custom User model. Extend here (XP, level, language preference, etc.)
without touching any other app.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Extended user. AbstractUser already gives us:
    username, email, first_name, last_name, password, is_active, date_joined.

    Add VocabVault-specific fields below.
    """
    # Gamification (stub – flesh out in a future sprint)
    xp = models.PositiveIntegerField(default=0)
    level = models.PositiveSmallIntegerField(default=1)
    streak_days = models.PositiveSmallIntegerField(default=0)
    last_activity = models.DateField(null=True, blank=True)

    class Meta:
        verbose_name = "User"

    def __str__(self):
        return self.username
