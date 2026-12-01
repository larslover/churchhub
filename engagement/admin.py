from django.contrib import admin
from .models import VisitorMessage


@admin.register(VisitorMessage)
class VisitorMessageAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "created_at",
        "is_approved",
    )

    list_filter = ("is_approved", "created_at")

    search_fields = ("name", "message")

    list_editable = ("is_approved",)

    readonly_fields = ("created_at",)
