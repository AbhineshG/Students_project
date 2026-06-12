from django.db import models


class SurveyResponse(models.Model):
    AGE_GROUPS = [
        ('18-24', '18-24'),
        ('25-34', '25-34'),
        ('35-44', '35-44'),
        ('45-54', '45-54'),
        ('55+', '55+'),
    ]
    INCOME_BRACKETS = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]
    DECISION_FACTORS = [
        ('Price', 'Price'),
        ('Quality', 'Quality'),
        ('Brand', 'Brand'),
        ('Reviews', 'Reviews'),
        ('Convenience', 'Convenience'),
        ('Sustainability', 'Sustainability'),
    ]
    CHANNELS = [
        ('Online', 'Online'),
        ('In-Store', 'In-Store'),
        ('Mobile App', 'Mobile App'),
        ('Social Media', 'Social Media'),
    ]

    respondent_id = models.CharField(max_length=20)
    age_group = models.CharField(max_length=10, choices=AGE_GROUPS)
    income_bracket = models.CharField(max_length=10, choices=INCOME_BRACKETS)
    purchase_frequency = models.CharField(max_length=30)
    decision_factor = models.CharField(max_length=20, choices=DECISION_FACTORS)
    satisfaction_rating = models.IntegerField()
    preferred_channel = models.CharField(max_length=20, choices=CHANNELS)
    survey_date = models.DateField()

    class Meta:
        ordering = ['-survey_date']

    def __str__(self):
        return self.respondent_id


class BehaviorInsight(models.Model):
    segment = models.CharField(max_length=80)
    insight = models.TextField()
    recommendation = models.TextField()
    impact_score = models.IntegerField(help_text='Impact 1-100')
    is_ai_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        ordering = ['-impact_score']

    def __str__(self):
        return self.segment
