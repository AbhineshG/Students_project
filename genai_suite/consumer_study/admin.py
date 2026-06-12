from django.contrib import admin

from .models import BehaviorInsight, SurveyResponse

admin.site.register(SurveyResponse)
admin.site.register(BehaviorInsight)
