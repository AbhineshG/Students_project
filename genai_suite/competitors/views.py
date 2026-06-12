from django.db.models import Count
from django.shortcuts import render

from .models import Competitor, CompetitorStrategy


def dashboard(request):
    competitors = Competitor.objects.prefetch_related('strategies').all()
    strategies = CompetitorStrategy.objects.select_related('competitor').all()

    strategy_by_type = (
        strategies.values('strategy_type')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    context = {
        'competitors': competitors,
        'total_competitors': competitors.count(),
        'avg_market_share': sum(c.market_share for c in competitors) / max(competitors.count(), 1),
        'strategy_by_type': list(strategy_by_type),
        'recent_strategies': strategies[:8],
        'industry': competitors.first().industry if competitors.exists() else 'Retail',
    }
    return render(request, 'competitors/dashboard.html', context)
