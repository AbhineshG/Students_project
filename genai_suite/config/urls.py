from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('sentiment/', include('sentiment.urls')),
    path('forecasting/', include('forecasting.urls')),
    path('competitors/', include('competitors.urls')),
    path('consumer-study/', include('consumer_study.urls')),
    path('consumer-insights/', include('consumer_insights.urls')),
]
