from django.urls import path

from . import views

app_name = 'consumer_insights'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
]
