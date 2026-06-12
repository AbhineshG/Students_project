from django.db.models import Avg, Count, Q
from django.shortcuts import render

from .models import ProductReview, SocialComment


def _get_filter_options():
    return {
        'products': list(
            ProductReview.objects.values_list('product', flat=True).distinct().order_by('product')
        ),
        'sentiments': ['positive', 'neutral', 'negative'],
        'sources': [c[0] for c in ProductReview.SOURCE_CHOICES],
        'platforms': [c[0] for c in SocialComment.PLATFORM_CHOICES],
    }


def dashboard(request):
    product = request.GET.get('product', '').strip()
    sentiment = request.GET.get('sentiment', '').strip()
    source = request.GET.get('source', '').strip()
    platform = request.GET.get('platform', '').strip()

    reviews = ProductReview.objects.all()
    comments = SocialComment.objects.all()

    if product:
        reviews = reviews.filter(product=product)
        comments = comments.filter(
            Q(product=product) | Q(text__icontains=product)
        )
    if sentiment:
        reviews = reviews.filter(sentiment=sentiment)
        comments = comments.filter(sentiment=sentiment)
    if source:
        reviews = reviews.filter(source=source)
    if platform:
        comments = comments.filter(platform=platform)

    sentiment_breakdown = list(
        reviews.values('sentiment').annotate(count=Count('id')).order_by('sentiment')
    )
    platform_breakdown = list(
        comments.values('platform')
        .annotate(count=Count('id'), avg_score=Avg('score'))
        .order_by('-count')
    )
    product_scores = list(
        reviews.values('product')
        .annotate(avg_score=Avg('score'), count=Count('id'))
        .order_by('-avg_score')
    )

    recommendations = []
    for r in reviews.filter(sentiment='negative')[:5]:
        recommendations.append({
            'area': r.product,
            'issue': r.text[:80] + '...' if len(r.text) > 80 else r.text,
            'action': 'Improve product quality and respond to customer feedback promptly.',
        })

    active_filters = {
        'product': product,
        'sentiment': sentiment,
        'source': source,
        'platform': platform,
    }
    has_filters = any(active_filters.values())

    context = {
        'total_reviews': reviews.count(),
        'total_comments': comments.count(),
        'avg_review_score': reviews.aggregate(avg=Avg('score'))['avg'] or 0,
        'avg_comment_score': comments.aggregate(avg=Avg('score'))['avg'] or 0,
        'sentiment_breakdown': sentiment_breakdown,
        'platform_breakdown': platform_breakdown,
        'product_scores': product_scores,
        'recent_reviews': reviews[:10],
        'recent_comments': comments[:20],
        'recommendations': recommendations,
        'filter_options': _get_filter_options(),
        'active_filters': active_filters,
        'has_filters': has_filters,
    }
    return render(request, 'sentiment/dashboard.html', context)
