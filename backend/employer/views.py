from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from users.models import UserProfile
from internships.models import Internship
from applications.models import Application
from .models import EmployerProfile
import os
import json


def check_employer_approved(user):
    try:
        profile = UserProfile.objects.get(user=user)
        return profile.role == 'employer' and profile.is_approved
    except UserProfile.DoesNotExist:
        return False


def employer_required(view_func):
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please login to access this page.')
            return redirect('users:login')
        
        if not check_employer_approved(request.user):
            messages.error(request, 'Your employer account is pending approval. Please wait for admin verification.')
            return redirect('homepage:home')
        
        return view_func(request, *args, **kwargs)
    return wrapper


@login_required
@employer_required
def dashboard(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        employer = EmployerProfile.objects.get_or_create(user=request.user)[0]
        
        total_internships = Internship.objects.filter(posted_by=request.user).count()
        active_internships = Internship.objects.filter(posted_by=request.user, is_active=True).count()
        closed_internships = Internship.objects.filter(posted_by=request.user, is_active=False).count()
        
        total_applications = Application.objects.filter(internship__posted_by=request.user).count()
        pending_applications = Application.objects.filter(internship__posted_by=request.user, status='pending').count()
        shortlisted_applications = Application.objects.filter(internship__posted_by=request.user, status='shortlisted').count()
        accepted_applications = Application.objects.filter(internship__posted_by=request.user, status='accepted').count()
        rejected_applications = Application.objects.filter(internship__posted_by=request.user, status='rejected').count()
        
        recent_internships = Internship.objects.filter(posted_by=request.user).order_by('-created_at')[:5]
        
        context = {
            'profile': profile,
            'employer': employer,
            'total_internships': total_internships,
            'active_internships': active_internships,
            'closed_internships': closed_internships,
            'total_applications': total_applications,
            'pending_applications': pending_applications,
            'shortlisted_applications': shortlisted_applications,
            'accepted_applications': accepted_applications,
            'rejected_applications': rejected_applications,
            'recent_internships': recent_internships,
        }
        return render(request, 'employer/dashboard.html', context)
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('homepage:home')


@login_required
@employer_required
def company_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        employer = EmployerProfile.objects.get_or_create(user=request.user)[0]
        
        context = {
            'profile': profile,
            'employer': employer,
        }
        return render(request, 'employer/company_profile.html', context)
    except UserProfile.DoesNotExist:
        messages.error(request, 'Profile not found.')
        return redirect('homepage:home')


@login_required
@employer_required
def update_company_profile(request):
    if request.method == 'POST':
        try:
            employer = EmployerProfile.objects.get(user=request.user)
            
            employer.company_name = request.POST.get('company_name', employer.company_name)
            employer.company_registration = request.POST.get('company_registration', employer.company_registration)
            employer.description = request.POST.get('description', employer.description)
            employer.industry = request.POST.get('industry', employer.industry)
            employer.company_size = request.POST.get('company_size', employer.company_size)
            employer.phone = request.POST.get('phone', employer.phone)
            employer.address = request.POST.get('address', employer.address)
            employer.city = request.POST.get('city', employer.city)
            employer.country = request.POST.get('country', employer.country)
            employer.website = request.POST.get('website', employer.website)
            employer.linkedin = request.POST.get('linkedin', employer.linkedin)
            employer.twitter = request.POST.get('twitter', employer.twitter)
            employer.facebook = request.POST.get('facebook', employer.facebook)
            employer.is_profile_complete = True
            employer.save()
            
            messages.success(request, 'Company profile updated successfully!')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
        
        return redirect('employer:company_profile')
    
    return redirect('employer:company_profile')


@login_required
@employer_required
def upload_company_logo(request):
    if request.method == 'POST' and request.FILES.get('company_logo'):
        try:
            employer = EmployerProfile.objects.get(user=request.user)
            
            if employer.company_logo:
                if os.path.isfile(employer.company_logo.path):
                    os.remove(employer.company_logo.path)
            
            employer.company_logo = request.FILES['company_logo']
            employer.save()
            
            messages.success(request, 'Company logo uploaded successfully!')
        except Exception as e:
            messages.error(request, f'Error uploading logo: {str(e)}')
        
        return redirect('employer:company_profile')
    
    return redirect('employer:company_profile')


@login_required
@employer_required
def upload_company_cover(request):
    if request.method == 'POST' and request.FILES.get('company_cover'):
        try:
            employer = EmployerProfile.objects.get(user=request.user)
            
            if employer.company_cover_image:
                if os.path.isfile(employer.company_cover_image.path):
                    os.remove(employer.company_cover_image.path)
            
            employer.company_cover_image = request.FILES['company_cover']
            employer.save()
            
            messages.success(request, 'Cover image uploaded successfully!')
        except Exception as e:
            messages.error(request, f'Error uploading cover: {str(e)}')
        
        return redirect('employer:company_profile')
    
    return redirect('employer:company_profile')


@login_required
@employer_required
def upload_company_images(request):
    if request.method == 'POST' and request.FILES.getlist('company_images'):
        try:
            employer = EmployerProfile.objects.get(user=request.user)
            
            current_images = employer.company_images or []
            
            for file in request.FILES.getlist('company_images'):
                file_path = default_storage.save(f'company_images/{file.name}', ContentFile(file.read()))
                current_images.append(file_path)
            
            employer.company_images = current_images
            employer.save()
            
            messages.success(request, f'{len(request.FILES.getlist("company_images"))} images uploaded successfully!')
        except Exception as e:
            messages.error(request, f'Error uploading images: {str(e)}')
        
        return redirect('employer:company_profile')
    
    return redirect('employer:company_profile')


@login_required
@employer_required
def delete_company_image(request, image_index):
    if request.method == 'POST':
        try:
            employer = EmployerProfile.objects.get(user=request.user)
            images = employer.company_images or []
            
            if 0 <= image_index < len(images):
                file_path = images[image_index]
                if os.path.isfile(file_path):
                    os.remove(file_path)
                
                images.pop(image_index)
                employer.company_images = images
                employer.save()
                
                messages.success(request, 'Image deleted successfully!')
            else:
                messages.error(request, 'Image not found.')
        except Exception as e:
            messages.error(request, f'Error deleting image: {str(e)}')
        
        return redirect('employer:company_profile')
    
    return redirect('employer:company_profile')


@login_required
@employer_required
def post_internship(request):
    if request.method == 'POST':
        try:
            title = request.POST.get('title')
            description = request.POST.get('description')
            location = request.POST.get('location')
            requirements = request.POST.get('requirements')
            deadline = request.POST.get('deadline')
            duration = request.POST.get('duration')
            internship_type = request.POST.get('type')
            max_applicants = request.POST.get('max_applicants', 50)
            
            is_active = request.POST.get('is_active') == 'true'
            is_application_open = request.POST.get('is_application_open') == 'true'
            
            internship = Internship.objects.create(
                title=title,
                description=description,
                location=location,
                requirements=requirements,
                deadline=deadline,
                duration=duration,
                type=internship_type,
                max_applicants=max_applicants,
                posted_by=request.user,
                is_active=is_active,
                is_application_open=is_application_open
            )
            
            if request.FILES.get('company_image'):
                internship.company_image = request.FILES['company_image']
                internship.save()
            
            messages.success(request, 'Internship posted successfully!')
            return redirect('employer:manage_internships')
        except Exception as e:
            messages.error(request, f'Error posting internship: {str(e)}')
    
    return render(request, 'employer/post_internship.html')


@login_required
@employer_required
def manage_internships(request):
    internships = Internship.objects.filter(posted_by=request.user).order_by('-created_at')
    context = {'internships': internships}
    return render(request, 'employer/manage_internships.html', context)


@login_required
@employer_required
def applications(request):
    applications_list = Application.objects.filter(
        internship__posted_by=request.user
    ).order_by('-applied_date').select_related('applicant', 'internship')
    
    total = applications_list.count()
    pending = applications_list.filter(status='pending').count()
    shortlisted = applications_list.filter(status='shortlisted').count()
    accepted = applications_list.filter(status='accepted').count()
    rejected = applications_list.filter(status='rejected').count()
    
    context = {
        'applications': applications_list,
        'total': total,
        'pending': pending,
        'shortlisted': shortlisted,
        'accepted': accepted,
        'rejected': rejected,
    }
    return render(request, 'employer/applications.html', context)


@login_required
@employer_required
def view_application(request, application_id):
    application = get_object_or_404(
        Application, 
        id=application_id, 
        internship__posted_by=request.user
    )
    context = {'application': application}
    return render(request, 'employer/view_application.html', context)


@login_required
@employer_required
def update_application_status(request, application_id):
    if request.method == 'POST':
        application = get_object_or_404(
            Application, 
            id=application_id, 
            internship__posted_by=request.user
        )
        
        new_status = request.POST.get('status')
        if new_status in ['pending', 'shortlisted', 'accepted', 'rejected']:
            application.status = new_status
            application.save()
            messages.success(request, f'Application status updated to {new_status.title()}')
        else:
            messages.error(request, 'Invalid status')
        
        return redirect('employer:view_application', application_id=application_id)
    
    return redirect('employer:applications')


@login_required
@employer_required
def delete_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id, posted_by=request.user)
    
    if request.method == 'POST':
        if internship.company_image:
            if os.path.isfile(internship.company_image.path):
                os.remove(internship.company_image.path)
        internship.delete()
        messages.success(request, 'Internship deleted successfully!')
        return redirect('employer:manage_internships')
    
    return redirect('employer:manage_internships')


@login_required
@employer_required
def toggle_internship_status(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id, posted_by=request.user)
    
    if request.method == 'POST':
        internship.is_active = not internship.is_active
        internship.save()
        status = "open" if internship.is_active else "closed"
        messages.success(request, f'Internship {status} successfully!')
    
    return redirect('employer:manage_internships')


@login_required
@employer_required
def toggle_application_status(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id, posted_by=request.user)
    
    if request.method == 'POST':
        internship.is_application_open = not internship.is_application_open
        internship.save()
        status = "open" if internship.is_application_open else "closed"
        messages.success(request, f'Application status updated! Internship is now {status} for applications.')
    
    return redirect('employer:manage_internships')