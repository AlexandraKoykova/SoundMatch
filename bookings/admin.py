from django.contrib import admin

# Register your models here.

from .models import BookingNotification


@admin.register(BookingNotification)
class BookingNotificationAdmin(admin.ModelAdmin):
    list_display = ('booking_id', 'status', 'attempts', 'available_at', 'sent_at')
    list_filter = ('status',)
    readonly_fields = ('booking', 'status', 'attempts', 'available_at',
                       'claimed_at', 'sent_at', 'created_at')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
