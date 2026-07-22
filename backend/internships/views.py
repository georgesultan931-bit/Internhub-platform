from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from .models import Internship, SavedInternship
from applications.models import Application
from users.models import UserProfile


def browse_internships(request):
    internships = Internship.objects.filter(is_active=True).order_by('-created_at')
    context = {
        'internships': internships,
    }
    return render(request, 'internships/browse.html', context)


def recommended_internships(request):
    internships = Internship.objects.filter(is_active=True).order_by('-created_at')[:10]
    context = {
        'internships': internships,
    }
    return render(request, 'internships/recommended.html', context)


@login_required
def saved_internships(request):
    saved = SavedInternship.objects.filter(user=request.user).select_related('internship')
    context = {
        'saved': saved,
    }
    return render(request, 'internships/saved.html', context)


@login_required
def applications(request):
    applications_list = Application.objects.filter(applicant=request.user).order_by('-applied_date')
    context = {
        'applications': applications_list,
    }
    return render(request, 'internships/applications.html', context)


def internship_detail(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)
    
    has_applied = False
    is_saved = False
    is_employer = False
    
    if request.user.is_authenticated:
        # Check if user is the employer who posted this
        if internship.posted_by == request.user:
            is_employer = True
        else:
            has_applied = Application.objects.filter(applicant=request.user, internship=internship).exists()
            is_saved = SavedInternship.objects.filter(user=request.user, internship=internship).exists()
    
    context = {
        'internship': internship,
        'has_applied': has_applied,
        'is_saved': is_saved,
        'is_employer': is_employer,
        'is_admin': request.user.is_superuser or request.user.is_staff,
    }
    return render(request, 'internships/detail.html', context)


@login_required
def apply_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)
    
    if Application.objects.filter(applicant=request.user, internship=internship).exists():
        messages.warning(request, 'You have already applied for this internship.')
        return redirect('internships:detail', internship_id=internship_id)
    
    if request.method == 'POST':
        cover_letter = request.POST.get('cover_letter', '')
        
        Application.objects.create(
            applicant=request.user,
            internship=internship,
            cover_letter=cover_letter,
            status='pending'
        )
        
        messages.success(request, 'Application submitted successfully!')
        return redirect('internships:applications')
    
    return redirect('internships:detail', internship_id=internship_id)


@login_required
def save_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)
    
    if SavedInternship.objects.filter(user=request.user, internship=internship).exists():
        messages.warning(request, 'You already saved this internship.')
    else:
        SavedInternship.objects.create(user=request.user, internship=internship)
        messages.success(request, 'Internship saved!')
    
    return redirect('internships:detail', internship_id=internship_id)


@login_required
def unsave_internship(request, internship_id):
    internship = get_object_or_404(Internship, id=internship_id)
    
    SavedInternship.objects.filter(user=request.user, internship=internship).delete()
    messages.success(request, 'Internship unsaved!')
    
    return redirect('internships:detail', internship_id=internship_id)