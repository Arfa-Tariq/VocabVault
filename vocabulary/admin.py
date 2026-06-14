from django.contrib import admin
from .models import VocabularyNote, Tag

@admin.register(VocabularyNote)
class VocabularyNoteAdmin(admin.ModelAdmin):
    list_display = ["word", "translation", "user", "difficulty", "times_seen", "created_at"]
    list_filter  = ["difficulty", "tags"]
    search_fields = ["word", "translation", "user__username"]

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "user", "color"]
