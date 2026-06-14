"""
vocabulary/models.py
---------------------
Self-contained data model for the Vocabulary Notes feature.
NO imports from other feature apps (accounts is the only allowed cross-dependency).
"""
from django.conf import settings
from django.db import models
from django.utils import timezone


class Tag(models.Model):
    """User-defined tags (e.g. 'A1', 'travel', 'chapter-3')."""
    user  = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vocab_tags")
    name  = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default="#70B8F5")  # hex colour

    class Meta:
        unique_together = ("user", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name


class VocabularyNote(models.Model):
    """
    One vocabulary entry owned by a user.
    All feature logic (flashcard generation, quiz sampling, daily picks)
    will query THIS model – they never import each other.
    """
    DIFFICULTY_CHOICES = [
        (1, "Easy"),
        (2, "Medium"),
        (3, "Hard"),
    ]

    user            = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="vocab_notes")
    word            = models.CharField(max_length=200)
    translation     = models.CharField(max_length=200)
    definition      = models.TextField(blank=True)
    example_sentence = models.TextField(blank=True)
    notes           = models.TextField(blank=True)
    tags            = models.ManyToManyField(Tag, blank=True, related_name="notes")
    difficulty      = models.PositiveSmallIntegerField(choices=DIFFICULTY_CHOICES, default=2)

    # Learning metadata (used by flashcards / quizzes independently)
    times_seen      = models.PositiveIntegerField(default=0)
    times_correct   = models.PositiveIntegerField(default=0)
    last_reviewed   = models.DateTimeField(null=True, blank=True)
    next_review     = models.DateTimeField(null=True, blank=True)

    created_at      = models.DateTimeField(default=timezone.now)
    updated_at      = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Vocabulary Note"

    def __str__(self):
        return f"{self.word} → {self.translation}"

    @property
    def accuracy(self):
        """Quick accuracy % for display."""
        if self.times_seen == 0:
            return None
        return round(self.times_correct / self.times_seen * 100)
