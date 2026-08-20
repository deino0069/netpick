from django.db import models
from .provider import Provider
class ServiceArea(models.Model):
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE,related_name="service_areas")
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["provider", "city", "state"], name="unique_provider_service_area")]

        ordering = ["state", "city"]

    def __str__(self):
        return f"{self.city}, {self.state} ({self.provider.name})"