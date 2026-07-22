from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Count
from users.models import UserProfile
from internships.models import Internship
from applications.models import Application
import os
import json


@login_required
def dashboard(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        
        # Get applications
        applications = Application.objects.filter(applicant=request.user)
        total_applications = applications.count()
        pending_applications = applications.filter(status='pending').count()
        accepted_applications = applications.filter(status='accepted').count()
        rejected_applications = applications.filter(status='rejected').count()
        shortlisted_applications = applications.filter(status='shortlisted').count()
        
        # Get monthly application data for chart
        from django.db.models import Q
        import datetime
        
        monthly_data = []
        current_year = datetime.datetime.now().year
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        for i in range(1, 13):
            month_start = datetime.datetime(current_year, i, 1)
            if i == 12:
                month_end = datetime.datetime(current_year + 1, 1, 1)
            else:
                month_end = datetime.datetime(current_year, i + 1, 1)
            
            count = Application.objects.filter(
                applicant=request.user,
                applied_date__gte=month_start,
                applied_date__lt=month_end
            ).count()
            monthly_data.append(count)
        
        # Get saved internships
        saved_internships = Internship.objects.none()
        
        context = {
            'profile': profile,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'accepted_applications': accepted_applications,
            'rejected_applications': rejected_applications,
            'shortlisted_applications': shortlisted_applications,
            'saved_internships': saved_internships,
            'monthly_data': monthly_data,
            'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
        }
        return render(request, 'student_dashboard/dashboard.html', context)
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('homepage:home')


@login_required
def profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        context = {
            'profile': profile,
            'user': request.user,
        }
        return render(request, 'student_dashboard/profile.html', context)
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('homepage:home')


@login_required
def profile_edit(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        
        if request.method == 'POST':
            user = request.user
            
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.email = request.POST.get('email', user.email)
            user.save()
            
            profile.phone = request.POST.get('phone', profile.phone)
            profile.location = request.POST.get('location', profile.location)
            profile.bio = request.POST.get('bio', profile.bio)
            profile.institution = request.POST.get('institution', profile.institution)
            profile.course = request.POST.get('course', profile.course)
            profile.year_of_study = request.POST.get('year_of_study', profile.year_of_study)
            
            skills = request.POST.get('skills', '')
            if skills:
                profile.skills = [s.strip() for s in skills.split(',') if s.strip()]
            else:
                profile.skills = []
            
            profile.is_profile_complete = True
            profile.save()
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('student_dashboard:profile')
        
        context = {
            'profile': profile,
            'user': request.user,
        }
        return render(request, 'student_dashboard/profile_edit.html', context)
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('homepage:home')


@login_required
def profile_update(request):
    if request.method == 'POST':
        try:
            profile = UserProfile.objects.get(user=request.user)
            user = request.user
            
            user.first_name = request.POST.get('first_name', user.first_name)
            user.last_name = request.POST.get('last_name', user.last_name)
            user.email = request.POST.get('email', user.email)
            user.save()
            
            profile.phone = request.POST.get('phone', profile.phone)
            profile.location = request.POST.get('location', profile.location)
            profile.bio = request.POST.get('bio', profile.bio)
            profile.institution = request.POST.get('institution', profile.institution)
            profile.course = request.POST.get('course', profile.course)
            profile.year_of_study = request.POST.get('year_of_study', profile.year_of_study)
            
            skills = request.POST.get('skills', '')
            if skills:
                profile.skills = [s.strip() for s in skills.split(',') if s.strip()]
            else:
                profile.skills = []
            
            profile.is_profile_complete = True
            profile.save()
            
            messages.success(request, 'Profile updated successfully!')
        except Exception as e:
            messages.error(request, f'Error updating profile: {str(e)}')
        
        return redirect('student_dashboard:profile')
    
    return redirect('student_dashboard:profile_edit')


@login_required
def upload_profile_image(request):
    if request.method == 'POST' and request.FILES.get('profile_image'):
        try:
            profile = UserProfile.objects.get(user=request.user)
            
            if profile.profile_image:
                if os.path.isfile(profile.profile_image.path):
                    os.remove(profile.profile_image.path)
            
            profile.profile_image = request.FILES['profile_image']
            profile.save()
            
            messages.success(request, 'Profile image updated successfully!')
        except Exception as e:
            messages.error(request, f'Error uploading image: {str(e)}')
        
        return redirect('student_dashboard:profile')
    
    return redirect('student_dashboard:profile')


@login_required
def internships(request):
    internships_list = Internship.objects.filter(is_active=True)
    context = {
        'internships': internships_list,
    }
    return render(request, 'student_dashboard/internships.html', context)


@login_required
def recommended(request):
    context = {}
    return render(request, 'student_dashboard/recommended.html', context)


@login_required
def applications(request):
    applications_list = Application.objects.filter(applicant=request.user).order_by('-applied_date')
    context = {
        'applications': applications_list,
    }
    return render(request, 'student_dashboard/applications.html', context)


@login_required
def saved(request):
    saved_list = Internship.objects.none()
    context = {
        'saved_internships': saved_list,
    }
    return render(request, 'student_dashboard/saved.html', context)