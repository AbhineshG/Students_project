from django.db import models

REGIONS = ['East', 'Central', 'West']
SALES_STAGES = ['Lead', 'Qualify', 'Solution', 'Proposal', 'Finalize']
OPPORTUNITY_SIZES = ['Small', 'Medium', 'Large']
PARTNER_OPTIONS = ['Yes', 'No']

STAGE_PROBABILITY = {
    'Lead': 0.10,
    'Qualify': 0.25,
    'Solution': 0.50,
    'Proposal': 0.75,
    'Finalize': 0.95,
}


class Opportunity(models.Model):
    opportunity_id = models.CharField(max_length=20, unique=True)
    opportunity_date = models.DateField()
    region = models.CharField(max_length=20)
    sales_stage = models.CharField(max_length=20)
    opportunity_size = models.CharField(max_length=20)
    partner_driven = models.CharField(max_length=5)
    revenue = models.DecimalField(max_digits=14, decimal_places=2)
    factored_revenue = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        ordering = ['-opportunity_date']
        verbose_name_plural = 'Opportunities'

    def __str__(self):
        return self.opportunity_id
