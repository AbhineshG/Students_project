from django.contrib import admin

from .models import ForecastInsight, SalesRecord

admin.site.register(SalesRecord)
admin.site.register(ForecastInsight)
