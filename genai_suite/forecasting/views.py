from django.db.models import Avg, Sum
from django.shortcuts import render

from .models import ForecastInsight, SalesRecord


def dashboard(request):
    records = SalesRecord.objects.all()

    monthly_totals = (
        records.values('month')
        .annotate(
            actual=Sum('actual_sales'),
            forecast=Sum('forecast_sales'),
        )
        .order_by('month')
    )

    category_forecast = (
        records.values('product_category')
        .annotate(
            actual=Sum('actual_sales'),
            forecast=Sum('forecast_sales'),
            avg_seasonality=Avg('seasonality_factor'),
        )
        .order_by('-forecast')
    )

    region_data = (
        records.values('region')
        .annotate(actual=Sum('actual_sales'), forecast=Sum('forecast_sales'))
        .order_by('region')
    )

    total_actual = records.aggregate(t=Sum('actual_sales'))['t'] or 0
    total_forecast = records.aggregate(t=Sum('forecast_sales'))['t'] or 0

    context = {
        'total_actual': total_actual,
        'total_forecast': total_forecast,
        'accuracy': max(0, 100 - abs(float(total_forecast - total_actual) / float(total_actual or 1) * 100)),
        'monthly_totals': list(monthly_totals),
        'category_forecast': list(category_forecast),
        'region_data': list(region_data),
        'insights': ForecastInsight.objects.all()[:6],
        'recent_records': records.order_by('-month')[:12],
    }
    return render(request, 'forecasting/dashboard.html', context)
