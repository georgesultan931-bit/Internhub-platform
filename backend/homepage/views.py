from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from users.models import UserProfile


def HomePageView(request):
    context = {
        'active_menu': 'home',
    }
    if request.user.is_authenticated:
        try:
            profile = UserProfile.objects.get(user=request.user)
            context['user_role'] = profile.role
        except UserProfile.DoesNotExist:
            context['user_role'] = None
    return render(request, 'homepage/home.html', context)


@login_required
def DashboardView(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
        
        if profile.role == 'admin' or request.user.is_superuser:
            return redirect('admin_dashboard:dashboard')
        elif profile.role == 'supervisor':
            return redirect('supervisor:dashboard')
        elif profile.role == 'employer':
            return redirect('employer:dashboard')
        elif profile.role == 'student':
            return redirect('student_dashboard:dashboard')
        elif profile.role == 'institution':
            return redirect('institution:dashboard')
        else:
            return redirect('homepage:home')
    except UserProfile.DoesNotExist:
        return redirect('homepage:home')