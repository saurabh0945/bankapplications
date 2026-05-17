"""
URL configuration for bankapplications project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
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
from django.urls import include, path
from django.conf.urls import handler404
from website import views

handler404 = views.custom_404_view



urlpatterns = [
    path('', views.login),
    
    path('Register/', views.Register),
    path('create_account/', views.create_account),
    path('login_process/', views.login_process),
    path('bank_informations/', views.bank_informations),
    path('save_bank_info/', views.save_bank_info),
    path("bank_login/", views.bank_login),
    path("bank_login_process/", views.bank_login_process),
    path("bank_details/", views.bank_details, name = 'bank_details'),
    path('view_balance/', views.view_balance, name='view_balance'),
    path("transfer_money/", views.transfer_money),
    path("all_transactions/", views.all_transactions, name="all_transactions"),
    path("withdraw_money/", views.withdraw_money, name="withdraw_money"),
    path('profile_view/', views.profile_view, name='profile'),
    path('user_profile/', views.user_profile, name='user_profile'),
    path('verify_pin/', views.verify_pin, name='verify_pin'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path("clear_transactions/", views.clear_transactions, name="clear_transactions"),
    path("acc_logout/", views.acc_logout, name='acc_logout'),
    path("dashboard_logout/", views.dashboard_logout, name='dashboard_logout'),
    path('Dashboard/', views.Dashboard),
    path('Messages/',views.Messages),
    path('admin/', admin.site.urls),
    path('get_messages/',views.get_messages, name='get_messages'),

    #path('website/', include('website.urls')),  # Include the website URLs
]
