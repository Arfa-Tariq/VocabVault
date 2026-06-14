"""accounts/urls.py – auth routes only."""
from django.urls import path
from . import views

app_name = "accounts"

urlpatterns = [
    path("",           views.landing_view,   name="landing"),
    path("signup/",    views.signup_view,     name="signup"),
    path("login/",     views.login_view,      name="login"),
    path("logout/",    views.logout_view,     name="logout"),
    path("dashboard/", views.dashboard_view,  name="dashboard"),
]
