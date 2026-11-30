from django.contrib import admin

from .models import ResidentProfile


@admin.register(ResidentProfile)
class ResidentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'hostel_block', 'updated_at')
    search_fields = ('user__username', 'user__email', 'hostel_block')
