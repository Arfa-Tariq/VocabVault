"""
accounts/views.py
-----------------
Auth views: landing, signup, login, logout, dashboard.
No cross-feature imports at module level. Dashboard pulls stats via local import.
"""
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import SignUpForm, LoginForm


def landing_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    stats = [
        ("Words Learned", "50K+"),
        ("Happy Learners", "10K+"),
        ("Success Rate",   "98%"),
    ]
    return render(request, "accounts/landing.html", {"stats": stats})


def signup_view(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("accounts:dashboard")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard")
    if request.method == "POST":
        form = LoginForm(data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect(request.GET.get("next", "accounts:dashboard"))
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("accounts:login")


@login_required
def dashboard_view(request):
    from vocabulary.models import VocabularyNote  # local import keeps apps decoupled
    stats = {
        "word_count": VocabularyNote.objects.filter(user=request.user).count(),
        "xp":         request.user.xp,
        "level":      request.user.level,
        "streak":     request.user.streak_days,
    }
    return render(request, "accounts/dashboard.html", {"stats": stats})
