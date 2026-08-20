from django.db import models


class Provider(models.Model):
    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to="providers/logos/", blank=True, null=True)
    website = models.URLField(unique=True)
    customer_care = models.CharField(max_length=20)
    description = models.TextField(blank=True)
    slug = models.SlugField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name
