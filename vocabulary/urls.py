"""vocabulary/urls.py – all routes under /vault/"""
from django.urls import path
from . import views

app_name = "vocabulary"

urlpatterns = [
    path("",              views.vault_view,       name="vault"),
    path("add/",          views.note_create_view,  name="note_create"),
    path("<int:pk>/edit/", views.note_edit_view,   name="note_edit"),
    path("<int:pk>/delete/", views.note_delete_view, name="note_delete"),
    path("<int:pk>/api/",  views.note_detail_api,  name="note_api"),
]
