from django.db import models


class SalesRecord(models.Model):
    REGION_CHOICES = [
        ('North', 'North'),
        ('South', 'South'),
        ('East', 'East'),
        ('West', 'West'),
    ]
    CATEGORY_CHOICES = [
        ('Electronics', 'Electronics'),
        ('Fashion', 'Fashion'),
        ('Home', 'Home & Living'),
        ('Grocery', 'Grocery'),
    ]

    month = models.DateField()
    product_category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)
    region = models.CharField(max_length=20, choices=REGION_CHOICES)
    actual_sales = models.DecimalField(max_digits=12, decimal_places=2)
    forecast_sales = models.DecimalField(max_digits=12, decimal_places=2)
    seasonality_factor = models.FloatField(default=1.0)

    class Meta:
        ordering = ['month']

    def __str__(self):
        return f'{self.product_category} - {self.month:%b %Y}'

    @property
    def variance_pct(self):
        if self.actual_sales == 0:
            return 0
        return float((self.forecast_sales - self.actual_sales) / self.actual_sales * 100)


class ForecastInsight(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    confidence = models.FloatField(help_text='Confidence 0-100')
    category = models.CharField(max_length=30)
    created_at = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-confidence']

    def __str__(self):
        return self.title
