from django.urls import path

from . import views

app_name = "custom_auth"

urlpatterns = [
    path("login/", views.login_api, name="login"),
    path("logout/", views.logout_api, name="logout"),
]
