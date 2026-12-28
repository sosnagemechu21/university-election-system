from django.urls import path

from . import views

app_name = "nominees"

urlpatterns = [path("", views.home, name="home")]
