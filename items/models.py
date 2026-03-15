"""
Item model with minimum three fields for CRUD operations.
"""
from django.db import models


class Item(models.Model):
    """Model for items: name, description, quantity (3+ fields)."""
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    quantity = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name
