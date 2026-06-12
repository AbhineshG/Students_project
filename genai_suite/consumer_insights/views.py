from django.shortcuts import render

from .aggregations import build_dashboard_context


def dashboard(request):
    context = build_dashboard_context()
    return render(request, 'consumer_insights/dashboard.html', context)
