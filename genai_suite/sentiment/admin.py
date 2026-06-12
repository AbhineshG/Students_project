from django.contrib import admin

from .models import ProductReview, SocialComment

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'source', 'sentiment', 'score', 'review_date')
    list_filter = ('product', 'sentiment', 'source')


@admin.register(SocialComment)
class SocialCommentAdmin(admin.ModelAdmin):
    list_display = ('product', 'platform', 'sentiment', 'score', 'comment_date')
    list_filter = ('product', 'platform', 'sentiment')
