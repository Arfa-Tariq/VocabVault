"""
vocabulary/views.py
--------------------
CRUD views for Vocabulary Notes.
All views require login. Zero coupling to flashcards, quizzes, etc.
"""
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import VocabularyNoteForm
from .models import VocabularyNote, Tag


# ── List / Vault ──────────────────────────────────────────────────────────────

@login_required
def vault_view(request):
    """Main Vocabulary Vault page – list all notes with search + tag filter."""
    qs = VocabularyNote.objects.filter(user=request.user).prefetch_related("tags")

    # Search
    query = request.GET.get("q", "").strip()
    if query:
        qs = qs.filter(word__icontains=query) | qs.filter(translation__icontains=query)

    # Tag filter
    tag_filter = request.GET.get("tag", "").strip()
    if tag_filter:
        qs = qs.filter(tags__name=tag_filter)

    # Difficulty filter
    diff = request.GET.get("difficulty", "").strip()
    if diff.isdigit():
        qs = qs.filter(difficulty=int(diff))

    all_tags = Tag.objects.filter(user=request.user)

    ctx = {
        "notes": qs,
        "all_tags": all_tags,
        "query": query,
        "tag_filter": tag_filter,
        "diff_filter": diff,
        "form": VocabularyNoteForm(user=request.user),  # inline add form
    }
    return render(request, "vocabulary/vault.html", ctx)


# ── Create ────────────────────────────────────────────────────────────────────

@login_required
def note_create_view(request):
    """Dedicated add-word page (also handles inline POST from vault)."""
    if request.method == "POST":
        form = VocabularyNoteForm(request.POST, user=request.user)
        if form.is_valid():
            note = form.save_with_tags(commit=False)
            note.user = request.user
            note.save()
            form._sync_tags(note)
            messages.success(request, f'"{note.word}" added to your vault!')
            # AJAX support
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponse({"ok": True, "word": note.word, "id": note.pk})
            return redirect("vocabulary:vault")
        else:
            if request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    else:
        form = VocabularyNoteForm(user=request.user)

    return render(request, "vocabulary/note_form.html", {"form": form, "action": "Add"})


# ── Edit ──────────────────────────────────────────────────────────────────────

@login_required
def note_edit_view(request, pk):
    note = get_object_or_404(VocabularyNote, pk=pk, user=request.user)
    if request.method == "POST":
        form = VocabularyNoteForm(request.POST, instance=note, user=request.user)
        if form.is_valid():
            form.save_with_tags()
            messages.success(request, f'"{note.word}" updated.')
            return redirect("vocabulary:vault")
    else:
        form = VocabularyNoteForm(instance=note, user=request.user)

    return render(request, "vocabulary/note_form.html", {"form": form, "action": "Edit", "note": note})


# ── Delete ────────────────────────────────────────────────────────────────────

@login_required
@require_POST
def note_delete_view(request, pk):
    note = get_object_or_404(VocabularyNote, pk=pk, user=request.user)
    word = note.word
    note.delete()
    messages.success(request, f'"{word}" removed from your vault.')
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": True})
    return redirect("vocabulary:vault")


# ── Detail (JSON – used by flashcards/quizzes later) ─────────────────────────

@login_required
def note_detail_api(request, pk):
    """
    Lightweight JSON endpoint so future feature apps can read a note
    without importing vocabulary models directly.
    """
    note = get_object_or_404(VocabularyNote, pk=pk, user=request.user)
    return JsonResponse({
        "id": note.pk,
        "word": note.word,
        "translation": note.translation,
        "definition": note.definition,
        "example_sentence": note.example_sentence,
        "tags": list(note.tags.values_list("name", flat=True)),
        "difficulty": note.difficulty,
        "accuracy": note.accuracy,
    })
