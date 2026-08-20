from django.db import models
from .provider import Provider


class Plan(models.Model):
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE, related_name="plans")
    name = models.CharField(max_length=100)
    monthly_price = models.DecimalField(max_digits=8, decimal_places=2, db_index=True)
    speed_mbps = models.PositiveIntegerField(db_index=True)
    data_cap_gb = models.PositiveIntegerField(null=True, blank=True, help_text="Leave empty for unlimited plans.")
    validity_days = models.PositiveIntegerField(default=30)
    installation_charge = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    ott_bundle = models.JSONField(default=list, blank=True, help_text="Example: ['Netflix', 'JioHotstar']")
    buy_url = models.URLField()
    slug = models.SlugField(max_length=255,blank=True)
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["provider", "name"], name="unique_provider_plan"
            )
        ]

    def __str__(self):
        return f"{self.provider.name} - {self.name}"
