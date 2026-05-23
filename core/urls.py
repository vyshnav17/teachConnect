from django.urls import path

from . import views

app_name = 'core'

urlpatterns = [
    path('', views.landing_page, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/candidate/', views.candidate_signup, name='candidate_signup'),
    path('signup/school/', views.school_signup, name='school_signup'),
    path('dashboard/candidate/', views.candidate_dashboard, name='candidate_dashboard'),
    path('dashboard/school/', views.school_dashboard, name='school_dashboard'),
    path('interview/request/<int:candidate_id>/', views.request_interview, name='request_interview'),
    path('offer/upload/<int:candidate_id>/', views.upload_offer, name='upload_offer'),
    path('register/', views.register_page, name='register'),
    path('process/candidate/', views.candidate_process, name='candidate_process'),
    path('process/school/', views.school_process, name='school_process'),
    path('dashboard/candidate/resume/update/', views.update_resume, name='update_resume'),
    path('dashboard/candidate/payment/upload/', views.upload_payment, name='upload_payment'),
    path('terms/', views.terms, name='terms'),
    path('refund-policy/', views.refund_policy, name='refund_policy'),
]
