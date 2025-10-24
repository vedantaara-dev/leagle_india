# accounts/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('ajax-login/', views.ajax_login, name='ajax_login'),
    path('ajax-signup/', views.ajax_signup, name='ajax_signup'),
    path('logout/', views.logout_user, name='logout_user'),
]
