from django.db import models


class ProductReview(models.Model):
    SENTIMENT_CHOICES = [
        ('positive', 'Positive'),
        ('neutral', 'Neutral'),
        ('negative', 'Negative'),
    ]
    SOURCE_CHOICES = [
        ('Amazon', 'Amazon'),
        ('Flipkart', 'Flipkart'),
        ('Website', 'Website'),
    ]

    product = models.CharField(max_length=120)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    text = models.TextField()
    sentiment = models.CharField(max_length=10, choices=SENTIMENT_CHOICES)
    score = models.FloatField(help_text='Sentiment score from -1 to 1')
    review_date = models.DateField()

    class Meta:
        ordering = ['-review_date']

    def __str__(self):
        return f'{self.product} ({self.sentiment})'


class SocialComment(models.Model):
    SENTIMENT_CHOICES = ProductReview.SENTIMENT_CHOICES
    PLATFORM_CHOICES = [
        ('Twitter', 'Twitter'),
        ('Instagram', 'Instagram'),
        ('Facebook', 'Facebook'),
        ('YouTube', 'YouTube'),
    ]

    product = models.CharField(max_length=120, blank=True, default='')
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    text = models.TextField()
    sentiment = models.CharField(max_length=10, choices=SENTIMENT_CHOICES)
    score = models.FloatField()
    comment_date = models.DateField()

    class Meta:
        ordering = ['-comment_date']

    def __str__(self):
        return f'{self.platform} ({self.sentiment})'
