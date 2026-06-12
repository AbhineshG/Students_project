from django.db.models import Avg, Count, Sum

from .models import OPPORTUNITY_SIZES, PARTNER_OPTIONS, REGIONS, SALES_STAGES, Opportunity

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def format_currency(value, compact=False):
    value = float(value)
    if compact:
        if value >= 1_000_000_000:
            return f'${value / 1_000_000_000:.0f}bn'
        if value >= 1_000_000:
            return f'${value / 1_000_000:.0f}M'
        if value >= 1_000:
            return f'${value / 1_000:.0f}K'
    return f'${value:,.0f}'


def build_dashboard_context():
    qs = Opportunity.objects.all()
    total = qs.count() or 1

    partner_size = []
    for partner in PARTNER_OPTIONS:
        row = {'partner': partner}
        for size in OPPORTUNITY_SIZES:
            row[size] = qs.filter(partner_driven=partner, opportunity_size=size).count()
        partner_size.append(row)

    partner_stage = []
    for partner in PARTNER_OPTIONS:
        row = {'partner': partner}
        for stage in ['Lead', 'Qualify', 'Solution']:
            row[stage] = qs.filter(partner_driven=partner, sales_stage=stage).count()
        partner_stage.append(row)

    region_data = [
        {'name': r, 'value': qs.filter(region=r).count()}
        for r in REGIONS
    ]

    month_stage = []
    for idx, month in enumerate(MONTHS):
        month_qs = qs.filter(opportunity_date__month=idx + 1)
        month_total = month_qs.count() or 1
        row = {'month': month}
        for stage in SALES_STAGES:
            row[stage] = month_qs.filter(sales_stage=stage).count() / month_total * 100
        month_stage.append(row)

    region_size = []
    for region in REGIONS:
        row = {'region': region}
        for size in OPPORTUNITY_SIZES:
            row[size] = qs.filter(region=region, opportunity_size=size).count()
        region_size.append(row)

    funnel = []
    for stage in SALES_STAGES:
        count = qs.filter(sales_stage=stage).count()
        funnel.append({
            'stage': stage,
            'count': count,
            'percentage': count / total * 100,
        })

    avg_revenue = []
    for partner in PARTNER_OPTIONS:
        row = {'partner': partner}
        for size in OPPORTUNITY_SIZES:
            filtered = qs.filter(partner_driven=partner, opportunity_size=size)
            row[size] = float(filtered.aggregate(avg=Avg('revenue'))['avg'] or 0)
        avg_revenue.append(row)

    revenue_stage = []
    for stage in SALES_STAGES:
        row = {'stage': stage}
        for partner in PARTNER_OPTIONS:
            row[partner] = float(
                qs.filter(sales_stage=stage, partner_driven=partner).aggregate(t=Sum('revenue'))['t'] or 0
            )
        revenue_stage.append(row)

    factored_by_size = []
    for size in reversed(OPPORTUNITY_SIZES):
        factored_by_size.append({
            'size': size,
            'value': float(qs.filter(opportunity_size=size).aggregate(t=Sum('factored_revenue'))['t'] or 0),
        })

    total_revenue = float(qs.aggregate(t=Sum('revenue'))['t'] or 0)
    total_factored = float(qs.aggregate(t=Sum('factored_revenue'))['t'] or 0)

    return {
        'opportunity_count': qs.count(),
        'total_revenue': total_revenue,
        'total_revenue_fmt': format_currency(total_revenue, compact=True),
        'total_factored': total_factored,
        'total_factored_fmt': format_currency(total_factored, compact=True),
        'partner_size': partner_size,
        'partner_stage': partner_stage,
        'region_data': region_data,
        'month_stage': month_stage,
        'region_size': region_size,
        'funnel': funnel,
        'avg_revenue': avg_revenue,
        'revenue_stage': revenue_stage,
        'factored_by_size': factored_by_size,
    }
