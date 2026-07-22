from django.urls import path
from . import views

app_name = 'student_dashboard'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/update/', views.profile_update, name='profile_update'),
    path('profile/upload-image/', views.upload_profile_image, name='upload_profile_image'),
    path('internships/', views.internships, name='internships'),
    path('recommended/', views.recommended, name='recommended'),
    path('applications/', views.applications, name='applications'),
    path('saved/', views.saved, name='saved'),
]