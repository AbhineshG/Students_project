from django.db import models


class Competitor(models.Model):
    name = models.CharField(max_length=120)
    industry = models.CharField(max_length=80)
    market_share = models.FloatField(help_text='Percentage')
    pricing_strategy = models.CharField(max_length=200)
    positioning = models.TextField()
    strength = models.TextField()
    weakness = models.TextField()
    website = models.URLField(blank=True)

    class Meta:
        ordering = ['-market_share']

    def __str__(self):
        return self.name


class CompetitorStrategy(models.Model):
    STRATEGY_TYPES = [
        ('Pricing', 'Pricing'),
        ('Marketing', 'Marketing'),
        ('Product', 'Product'),
        ('Distribution', 'Distribution'),
        ('Partnership', 'Partnership'),
    ]

    competitor = models.ForeignKey(Competitor, on_delete=models.CASCADE, related_name='strategies')
    strategy_type = models.CharField(max_length=20, choices=STRATEGY_TYPES)
    summary = models.TextField()
    observed_date = models.DateField()

    class Meta:
        ordering = ['-observed_date']
        verbose_name_plural = 'Competitor strategies'

    def __str__(self):
        return f'{self.competitor.name} - {self.strategy_type}'
