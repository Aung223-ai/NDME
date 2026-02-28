from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Conversation, Message


class CustomUserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'role', 'account_level', 'account_id', 'level_expiry', 'is_staff')
    list_filter = ('role', 'account_level', 'is_staff', 'is_active')
    list_editable = ('account_level',)
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Solar Expo', {
            'fields': ('role', 'account_level', 'level_expiry', 'account_id'),
        }),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Solar Expo', {
            'fields': ('role', 'account_level'),
        }),
    )


admin.site.register(User, CustomUserAdmin)
admin.site.register(Conversation)
admin.site.register(Message)
