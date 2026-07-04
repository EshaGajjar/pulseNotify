from django.contrib import admin

from .models import NotificationLog, PriceAlert, UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'created_at')


@admin.register(PriceAlert)
class PriceAlertAdmin(admin.ModelAdmin):
    list_display = (
        'user', 'origin', 'destination', 'threshold_price', 'status', 'created_at'
    )
    list_filter = ('status',)


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ('alert', 'triggered_price', 'notified_at')
