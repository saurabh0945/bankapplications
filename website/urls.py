from django.contrib import admin
from django.urls import path
from website import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.login),
    path('Register/', views.Register),
    path('create_account/', views.create_account),
    path('login_process/', views.login_process),
    path('bank_informations/', views.bank_informations),
    path('save_bank_info/', views.save_bank_info),
    path("bank_login/", views.bank_login),
    path("bank_login_process/", views.bank_login_process),
    path('profile_view/', views.profile_view, name='profile'),
    path('user_profile/', views.user_profile, name='user_profile'),
    path('verify_pin/', views.verify_pin, name='verify_pin'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path("bank_details/", views.bank_details),
    path('view_balance/', views.view_balance, name='view_balance'),
    path("transfer_money/", views.transfer_money),
    path("all_transactions/", views.all_transactions, name="all_transactions"),
    path("withdraw_money/", views.withdraw_money, name="withdraw_money"),
    path("clear_transactions/", views.clear_transactions, name="clear_transactions"),
    path("logout/", views.dashboard_logout),
    path('Dashboard/', views.Dashboard, name = 'Dashboard'),

]
