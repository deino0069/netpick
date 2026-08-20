from django.db import models
from django.contrib.auth.models import User
from broadband.models import Plan


class FavoritePlan(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="favorite_plans"
    )
    plan = models.ForeignKey(
        Plan, on_delete=models.CASCADE, related_name="favorited_by"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "plan"], name="unique_user_favorite_plan"
            ),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.plan.name}"

class EmailOtp(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE,related_name="email_otp")
    otp = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"OTP for {self.user.email}"