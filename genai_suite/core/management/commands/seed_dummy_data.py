import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand

from competitors.models import Competitor, CompetitorStrategy
from consumer_insights.models import STAGE_PROBABILITY, Opportunity
from consumer_study.models import BehaviorInsight, SurveyResponse
from forecasting.models import ForecastInsight, SalesRecord
from sentiment.models import ProductReview, SocialComment

PRODUCTS = [
    'SmartWatch Pro', 'Wireless Earbuds X', 'Laptop Stand', 'Fitness Tracker',
    'Bluetooth Speaker', 'Phone Case Ultra', 'USB-C Hub', 'Tablet Mini',
]
REVIEW_TEXTS = {
    'positive': [
        'Excellent product quality and fast delivery. Highly recommend!',
        'Amazing value for money. Works perfectly as described.',
        'Love the design and battery life is outstanding.',
        'Best purchase this year. Customer support was very helpful.',
    ],
    'neutral': [
        'Product is okay, nothing special but does the job.',
        'Average experience. Packaging could be better.',
        'Works fine but expected more features at this price.',
    ],
    'negative': [
        'Disappointed with build quality. Stopped working after a week.',
        'Not worth the price. Poor battery performance.',
        'Delivery was late and product had scratches on arrival.',
        'Customer service was unresponsive to my complaint.',
    ],
}
SOCIAL_TEMPLATES = {
    'positive': [
        'Just got the {product} — absolutely love it! #happy',
        '{product} is a game changer, highly recommend to everyone!',
        'Best purchase this month: {product}. Quality is top notch.',
        'Sharing my positive review of {product} with friends and family.',
    ],
    'neutral': [
        'Has anyone tried {product}? Thinking of buying one.',
        'Saw an ad for {product}, might check it out this weekend.',
        '{product} looks okay but not sure if worth the price.',
        'Mixed feelings about {product} — decent but nothing special.',
    ],
    'negative': [
        'Disappointed with my {product} — stopped working too soon.',
        '{product} customer support was unhelpful. Not happy.',
        'Overpriced! {product} does not live up to the hype.',
        'Returning my {product}. Build quality is poor.',
    ],
}
COMPETITORS = [
    ('TechNova Retail', 28.5, 'Competitive pricing with frequent discounts', 'Premium affordable electronics for young professionals'),
    ('ShopEase India', 22.0, 'Low-price leader with bundle offers', 'One-stop online marketplace for everyday needs'),
    ('BrandHive', 18.3, 'Premium pricing with loyalty rewards', 'Curated premium brands and exclusive collections'),
    ('QuickMart Digital', 15.2, 'Dynamic pricing based on demand', 'Fast delivery and wide product assortment'),
    ('ValuePoint Stores', 10.8, 'Everyday low prices', 'Budget-friendly shopping for mass market'),
]


class Command(BaseCommand):
    help = 'Load dummy data for GenAI business suite (Solutions 2, 6, 11, 17)'

    def handle(self, *args, **options):
        self.stdout.write('Clearing existing data...')
        ProductReview.objects.all().delete()
        SocialComment.objects.all().delete()
        SalesRecord.objects.all().delete()
        ForecastInsight.objects.all().delete()
        CompetitorStrategy.objects.all().delete()
        Competitor.objects.all().delete()
        SurveyResponse.objects.all().delete()
        BehaviorInsight.objects.all().delete()
        Opportunity.objects.all().delete()

        self._seed_sentiment()
        self._seed_forecasting()
        self._seed_competitors()
        self._seed_consumer_study()
        self._seed_consumer_insights()

        self.stdout.write(self.style.SUCCESS('Dummy data loaded successfully!'))

    def _seed_sentiment(self):
        sources = ['Amazon', 'Flipkart', 'Website']
        platforms = ['Twitter', 'Instagram', 'Facebook', 'YouTube']
        sentiments = ['positive', 'neutral', 'negative']
        weights = [0.55, 0.25, 0.20]
        score_map = {'positive': (0.4, 0.95), 'neutral': (-0.2, 0.3), 'negative': (-0.95, -0.3)}

        for i in range(80):
            sentiment = random.choices(sentiments, weights=weights)[0]
            lo, hi = score_map[sentiment]
            ProductReview.objects.create(
                product=random.choice(PRODUCTS),
                source=random.choice(sources),
                text=random.choice(REVIEW_TEXTS[sentiment]),
                sentiment=sentiment,
                score=round(random.uniform(lo, hi), 2),
                review_date=date.today() - timedelta(days=random.randint(1, 180)),
            )

        for i in range(120):
            product = random.choice(PRODUCTS)
            sentiment = random.choices(sentiments, weights=weights)[0]
            lo, hi = score_map[sentiment]
            template = random.choice(SOCIAL_TEMPLATES[sentiment])
            SocialComment.objects.create(
                product=product,
                platform=random.choice(platforms),
                text=template.format(product=product),
                sentiment=sentiment,
                score=round(random.uniform(lo, hi), 2),
                comment_date=date.today() - timedelta(days=random.randint(1, 90)),
            )
        self.stdout.write('  Sentiment data: 80 reviews, 120 social comments')

    def _seed_forecasting(self):
        categories = ['Electronics', 'Fashion', 'Home', 'Grocery']
        regions = ['North', 'South', 'East', 'West']
        seasonality = {1: 0.85, 2: 0.9, 3: 1.0, 4: 1.05, 5: 1.1, 6: 1.15,
                       7: 1.2, 8: 1.15, 9: 1.0, 10: 1.1, 11: 1.25, 12: 1.35}

        for month_num in range(1, 13):
            month_date = date(2025, month_num, 1)
            factor = seasonality[month_num]
            for category in categories:
                for region in regions:
                    base = random.uniform(80000, 250000) * factor
                    actual = Decimal(str(round(base, 2)))
                    forecast = Decimal(str(round(base * random.uniform(0.92, 1.08), 2)))
                    SalesRecord.objects.create(
                        month=month_date,
                        product_category=category,
                        region=region,
                        actual_sales=actual,
                        forecast_sales=forecast,
                        seasonality_factor=factor,
                    )

        insights = [
            ('Electronics peak in Q4', 'Holiday season drives 35% higher electronics sales. Increase inventory by November.', 92, 'Electronics'),
            ('Grocery stable growth', 'Grocery category shows consistent 8% YoY growth with low volatility.', 88, 'Grocery'),
            ('Fashion summer dip', 'Fashion sales decline 12% in monsoon months. Plan promotional campaigns.', 85, 'Fashion'),
            ('West region outperforms', 'West region exceeds forecast by 6% due to urban demand.', 79, 'Electronics'),
            ('Home category rising', 'Home & Living segment trending up with work-from-home demand.', 76, 'Home'),
        ]
        for title, desc, conf, cat in insights:
            ForecastInsight.objects.create(title=title, description=desc, confidence=conf, category=cat)
        self.stdout.write('  Forecasting data: 192 sales records, 5 insights')

    def _seed_competitors(self):
        industry = 'E-Commerce Retail'
        strengths = [
            'Strong brand recognition and wide product catalog.',
            'Efficient last-mile delivery network.',
            'Robust mobile app with high user engagement.',
            'Exclusive partnerships with top brands.',
            'Competitive pricing and cashback programs.',
        ]
        weaknesses = [
            'Limited presence in tier-3 cities.',
            'Higher return rates on fashion category.',
            'Customer support response time needs improvement.',
            'Dependency on third-party sellers.',
            'Marketing spend reducing profit margins.',
        ]

        for name, share, pricing, positioning in COMPETITORS:
            comp = Competitor.objects.create(
                name=name,
                industry=industry,
                market_share=share,
                pricing_strategy=pricing,
                positioning=positioning,
                strength=random.choice(strengths),
                weakness=random.choice(weaknesses),
                website=f'https://www.{name.lower().replace(" ", "")}.com',
            )
            for stype in ['Pricing', 'Marketing', 'Product', 'Distribution']:
                CompetitorStrategy.objects.create(
                    competitor=comp,
                    strategy_type=stype,
                    summary=f'{comp.name} launched a new {stype.lower()} initiative targeting market share growth.',
                    observed_date=date.today() - timedelta(days=random.randint(10, 120)),
                )
        self.stdout.write('  Competitor data: 5 competitors, 20 strategies')

    def _seed_consumer_study(self):
        ages = ['18-24', '25-34', '35-44', '45-54', '55+']
        incomes = ['Low', 'Medium', 'High']
        factors = ['Price', 'Quality', 'Brand', 'Reviews', 'Convenience', 'Sustainability']
        channels = ['Online', 'In-Store', 'Mobile App', 'Social Media']
        frequencies = ['Weekly', 'Monthly', 'Quarterly', 'Rarely']

        for i in range(120):
            SurveyResponse.objects.create(
                respondent_id=f'R-{i+1:04d}',
                age_group=random.choice(ages),
                income_bracket=random.choice(incomes),
                purchase_frequency=random.choice(frequencies),
                decision_factor=random.choice(factors),
                satisfaction_rating=random.randint(2, 5),
                preferred_channel=random.choice(channels),
                survey_date=date.today() - timedelta(days=random.randint(1, 60)),
            )

        insights = [
            ('Young shoppers (18-24)', 'Price sensitivity is highest in 18-24 age group. Discount campaigns drive 40% more conversions.', 'Introduce student discounts and flash sales on mobile app.', 91),
            ('Quality-focused segment', '35-44 age group prioritizes quality over price. Premium product lines show higher loyalty.', 'Highlight quality certifications and warranty in marketing.', 87),
            ('Review influence', '72% of respondents cite online reviews as a top-3 decision factor.', 'Invest in review collection and display verified buyer badges.', 85),
            ('Mobile-first buyers', 'Mobile App channel preferred by 45% of 25-34 demographic.', 'Optimize app checkout flow and push personalized offers.', 82),
            ('Sustainability trend', 'Sustainability awareness growing among high-income respondents.', 'Launch eco-friendly product line and carbon-neutral shipping option.', 78),
            ('In-store experience', 'In-store shoppers rate satisfaction 15% higher than online-only buyers.', 'Blend online-offline with click-and-collect and in-store demos.', 74),
        ]
        for segment, insight, rec, impact in insights:
            BehaviorInsight.objects.create(
                segment=segment, insight=insight, recommendation=rec, impact_score=impact,
            )
        self.stdout.write('  Consumer study: 120 survey responses, 6 insights')

    def _seed_consumer_insights(self):
        regions = ['East', 'Central', 'West']
        stages = ['Lead', 'Qualify', 'Solution', 'Proposal', 'Finalize']
        sizes = ['Small', 'Medium', 'Large']
        partners = ['Yes', 'No']
        region_weights = {'East': 0.32, 'Central': 0.38, 'West': 0.30}
        stage_weights = {'Lead': 0.28, 'Qualify': 0.24, 'Solution': 0.20, 'Proposal': 0.16, 'Finalize': 0.12}
        size_weights = {'Small': 0.40, 'Medium': 0.38, 'Large': 0.22}
        revenue_ranges = {
            'Small': (500_000, 2_000_000),
            'Medium': (2_000_000, 6_000_000),
            'Large': (6_000_000, 15_000_000),
        }

        def pick(weights):
            keys, vals = zip(*weights.items())
            return random.choices(keys, weights=vals)[0]

        for i in range(487):
            size = pick(size_weights)
            stage = pick(stage_weights)
            min_rev, max_rev = revenue_ranges[size]
            revenue = Decimal(str(round(random.uniform(min_rev, max_rev), 2)))
            factored = Decimal(str(round(float(revenue) * STAGE_PROBABILITY[stage], 2)))
            month = random.randint(1, 12)
            day = random.randint(1, 28)

            Opportunity.objects.create(
                opportunity_id=f'OPP-{i+1:04d}',
                opportunity_date=date(2025, month, day),
                region=pick(region_weights),
                sales_stage=stage,
                opportunity_size=size,
                partner_driven=random.choice(partners),
                revenue=revenue,
                factored_revenue=factored,
            )
        self.stdout.write('  Consumer insights: 487 opportunities')
