from django.db import models

# Create your models here.

from django.db import models


class VisitorMessage(models.Model):

    name = models.CharField(
        max_length=100,
        blank=True
    )

    message = models.TextField(
        max_length=1000
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_approved = models.BooleanField(
        default=False
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Visitor Message"
        verbose_name_plural = "Visitor Messages"

    def __str__(self):
        return self.name or f"Visitor message #{self.pk}"
