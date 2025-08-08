from django.contrib import admin
from OnlineBankingSystemApp.models import Contact, UserProfile

# Register your models here.

class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'submitted_at')
    search_fields = ('name', 'email', 'message')
    ordering = ('-submitted_at',)

admin.site.register(Contact)

class UserProfileAdmin(admin.ModelAdmin):  # Capital M and A
    list_display = ('user', 'mobile', 'address')

admin.site.register(UserProfile, UserProfileAdmin)
