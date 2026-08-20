from django.db import models
from django.core.exceptions import ValidationError

from .plan import Plan
from .service_area import ServiceArea

class PlanAreaAvailability(models.Model):
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE, related_name="available_areas")
    service_area = models.ForeignKey(ServiceArea, on_delete=models.CASCADE, related_name="available_plans")

    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["service_area", "plan"]
        constraints = [models.UniqueConstraint(fields=["plan", "service_area"], name="unique_plan_service_area")]

    def clean(self):
        if self.plan.provider != self.service_area.provider:
            raise ValidationError(
                "Plan and Service Area must belong to the same provider."
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.plan} → {self.service_area}"