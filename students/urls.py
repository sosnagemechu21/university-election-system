from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "students"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("login/", views.StudentLoginView.as_view(next_page="students:vote"), name="login"),
    path("logout/", LogoutView.as_view(next_page="nominees:home"), name="logout"),
    path("vote/", views.vote, name="vote"),
]
