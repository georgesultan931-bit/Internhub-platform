from django.urls import path
from . import views

app_name = 'employer'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('company-profile/', views.company_profile, name='company_profile'),
    path('company-profile/update/', views.update_company_profile, name='update_company_profile'),
    path('company-profile/upload-logo/', views.upload_company_logo, name='upload_company_logo'),
    path('company-profile/upload-cover/', views.upload_company_cover, name='upload_company_cover'),
    path('company-profile/upload-images/', views.upload_company_images, name='upload_company_images'),
    path('company-profile/delete-image/<int:image_index>/', views.delete_company_image, name='delete_company_image'),
    path('post-internship/', views.post_internship, name='post_internship'),
    path('manage-internships/', views.manage_internships, name='manage_internships'),
    path('applications/', views.applications, name='applications'),
    path('application/<int:application_id>/', views.view_application, name='view_application'),
    path('application/<int:application_id>/update/', views.update_application_status, name='update_application_status'),
    path('internship/<int:internship_id>/delete/', views.delete_internship, name='delete_internship'),
    path('internship/<int:internship_id>/toggle/', views.toggle_internship_status, name='toggle_internship_status'),
    path('internship/<int:internship_id>/toggle-application/', views.toggle_application_status, name='toggle_application_status'),
]