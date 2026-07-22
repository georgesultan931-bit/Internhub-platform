from django.urls import path
from . import views

app_name = 'homepage'

urlpatterns = [
    path('', views.HomePageView, name='home'),  # Remove .as_view()
    path('dashboard/', views.DashboardView, name='dashboard'),
]