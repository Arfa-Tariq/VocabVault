"""
vocabulary/forms.py
--------------------
Forms for adding / editing vocabulary notes.
Completely self-contained – no other feature imports.
"""
from django import forms
from .models import VocabularyNote, Tag


class VocabularyNoteForm(forms.ModelForm):
    """
    Main form for creating and editing a vocabulary entry.
    Tags are handled as a comma-separated text field for UX simplicity;
    we parse them in the view's save logic.
    """
    # Friendly tag input instead of a multi-select widget
    tag_input = forms.CharField(
        required=False,
        label="Tags",
        widget=forms.TextInput(attrs={"placeholder": "e.g. A1, travel, chapter-3"}),
        help_text="Comma-separated. Tags are created automatically if new.",
    )

    class Meta:
        model = VocabularyNote
        fields = [
            "word", "translation", "definition",
            "example_sentence", "notes", "difficulty",
        ]
        widgets = {
            "word":             forms.TextInput(attrs={"placeholder": "German word"}),
            "translation":      forms.TextInput(attrs={"placeholder": "English translation"}),
            "definition":       forms.Textarea(attrs={"rows": 2, "placeholder": "Optional definition"}),
            "example_sentence": forms.Textarea(attrs={"rows": 2, "placeholder": "Optional example sentence"}),
            "notes":            forms.Textarea(attrs={"rows": 2, "placeholder": "Personal notes"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._user = user
        # Pre-fill tag_input when editing
        if self.instance.pk:
            self.fields["tag_input"].initial = ", ".join(
                self.instance.tags.values_list("name", flat=True)
            )

    def save_with_tags(self, commit=True):
        """Save the note and handle tag parsing in one place."""
        note = super().save(commit=False)
        if commit:
            note.save()
            self._sync_tags(note)
        return note

    def _sync_tags(self, note):
        raw = self.cleaned_data.get("tag_input", "")
        names = [n.strip().lower() for n in raw.split(",") if n.strip()]
        tags = []
        for name in names:
            tag, _ = Tag.objects.get_or_create(user=self._user, name=name)
            tags.append(tag)
        note.tags.set(tags)
