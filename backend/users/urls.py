from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('signup/', views.signup, name='signup'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='profile_edit'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path('choose-registration/', views.choose_registration, name='choose_registration'),
    path('register-student/', views.register_student, name='register_student'),
    path('register-employer/', views.register_employer, name='register_employer'),
    path('register-institution/', views.register_institution, name='register_institution'),
    path('verify-email/', views.verify_email, name='verify_email'),
    path('verification-pending/', views.verification_pending, name='verification_pending'),
]