from django.urls import path

from . import views

app_name = 'consumer_study'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('analyze/', views.run_ai_analysis, name='run_ai_analysis'),
    path('chat/', views.agent_chat, name='agent_chat'),
    path('chat/clear/', views.clear_chat, name='clear_chat'),
]
