from django.contrib import admin

from .forms import DemoAdminForm
from .models import Demo


@admin.register(Demo)
class DemoAdmin(admin.ModelAdmin):
    form = DemoAdminForm
    fields = ("title", "video_url", "language", "category", "is_new", "created_at")
    readonly_fields = ("created_at",)
    list_display = ("id", "title", "language", "category", "video_url", "is_new", "created_at")
    list_filter = ("language", "category", "is_new")
    search_fields = ("title", "video_url")
    list_display_links = ("title",)
    list_per_page = 100
    date_hierarchy = "created_at"

    class Media:
        js = ("demos/admin/demo_form_v2.js",)
