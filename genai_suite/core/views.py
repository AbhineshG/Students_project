from django.shortcuts import render

from competitors.models import Competitor
from consumer_insights.models import Opportunity
from consumer_study.models import SurveyResponse
from forecasting.models import SalesRecord
from sentiment.models import ProductReview, SocialComment


def home(request):
    context = {
        'modules': [
            {
                'number': 2,
                'title': 'Customer Sentiment Analysis',
                'description': 'Analyze reviews and social comments to gauge customer sentiment.',
                'url_name': 'sentiment:dashboard',
                'icon': 'chat',
            },
            {
                'number': 6,
                'title': 'Predictive Sales Forecasting',
                'description': 'Forecast sales trends using historical data and seasonality.',
                'url_name': 'forecasting:dashboard',
                'icon': 'graph',
            },
            {
                'number': 11,
                'title': 'Automated Competitor Analysis',
                'description': 'Summarize competitor strategies, pricing, and positioning.',
                'url_name': 'competitors:dashboard',
                'icon': 'target',
            },
            {
                'number': 17,
                'title': 'AI-Assisted Consumer Behavior Study',
                'description': 'Analyze survey data on consumer decision-making patterns.',
                'url_name': 'consumer_study:dashboard',
                'icon': 'people',
            },
            {
                'number': 20,
                'title': 'AI-Driven Consumer Insights Dashboard',
                'description': 'Visualize consumer data and trends with AI-powered analytics.',
                'url_name': 'consumer_insights:dashboard',
                'icon': 'dashboard',
            },
        ],
        'stats': {
            'reviews': ProductReview.objects.count(),
            'social': SocialComment.objects.count(),
            'sales_records': SalesRecord.objects.count(),
            'competitors': Competitor.objects.count(),
            'surveys': SurveyResponse.objects.count(),
            'opportunities': Opportunity.objects.count(),
        },
    }
    return render(request, 'core/home.html', context)
