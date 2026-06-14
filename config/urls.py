"""
VocabVault – Root URL Configuration
-------------------------------------
Each feature app registers its own urls under a unique prefix.
Adding a new feature = adding one line here. No other file changes needed.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),

    # ── Core ──────────────────────────────────────────────────────────────────
    path("", include("accounts.urls", namespace="accounts")),

    # ── Features (each totally independent) ───────────────────────────────────
    path("vault/", include("vocabulary.urls", namespace="vocabulary")),
    # path("flashcards/", include("flashcards.urls", namespace="flashcards")),  # future
    # path("quizzes/",    include("quizzes.urls",    namespace="quizzes")),     # future
    # path("daily/",      include("daily.urls",      namespace="daily")),       # future
]
