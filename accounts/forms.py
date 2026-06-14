"""
accounts/forms.py
-----------------
Auth forms only. No vocabulary, quiz, or other feature logic here.
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import User


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ["username", "first_name", "last_name", "email", "password1", "password2"]


class LoginForm(AuthenticationForm):
    """Thin wrapper – lets us add styling attrs later."""
    username = forms.CharField(widget=forms.TextInput(attrs={"autofocus": True}))
