"""OnlineBankingSystemProject URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from OnlineBankingSystemApp import views
from OnlineBankingSystemApp.views import contact_view
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    path('home/', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),

    path('contact/', contact_view, name='contact'),

    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),

    path('generate-id/', views.generate_id_view, name='generate_id'),
    path('set-pin/', views.set_pin_view, name='set_pin'),

    path('transfer/', views.transfer_view, name='transfer'),
    path('transactions/', views.transaction_history, name='transaction_history'),
    path('balance/', views.account_balance, name='account_balance'),

    # Rename this to avoid name conflict
    path('login/options/', views.login_options, name='login_options'),
    path('login/user/', views.user_login, name='user_login'),
    path('login/admin/', views.admin_login, name='admin_login'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),


] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
