from django.urls import path
from . import views

app_name = 'internships'

urlpatterns = [
    path('browse/', views.browse_internships, name='browse'),
    path('recommended/', views.recommended_internships, name='recommended'),
    path('saved/', views.saved_internships, name='saved'),
    path('applications/', views.applications, name='applications'),
    path('<int:internship_id>/', views.internship_detail, name='detail'),
    path('<int:internship_id>/apply/', views.apply_internship, name='apply'),
    path('<int:internship_id>/save/', views.save_internship, name='save'),
    path('<int:internship_id>/unsave/', views.unsave_internship, name='unsave'),
]