from django.contrib import admin
from .models import CustomUser


@admin.register(CustomUser)
class UserAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'first_name',
        'last_name',
        'email',
        'phone',
        'account_number',
        'ifsc_code',
        'show_login_password',
        'security_pin',
        'balance',
        'branch',
        'account_type'
    )

    search_fields = (
        'first_name',
        'last_name',
        'email',
        'phone',
        'account_number'
    )

    list_filter = (
        'branch',
        'account_type',
        'city',
        'state'
    )

    # LOGIN PASSWORD SHOW
    def show_login_password(self, obj):
        return obj.password

    show_login_password.short_description = "Login Password"