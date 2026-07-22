from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from django.contrib.admin.views.decorators import staff_member_required
from .models import UserProfile
import secrets


@csrf_protect
@ensure_csrf_cookie
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        username = username.strip()
        
        if '@' in username:
            try:
                user_obj = User.objects.filter(email=username).first()
                if user_obj:
                    username = user_obj.username
            except:
                pass
        
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            
            try:
                profile = UserProfile.objects.get(user=user)
                
                if user.is_superuser or user.is_staff or profile.role == 'admin':
                    return redirect('admin_dashboard:dashboard')
                
                if profile.role in ['employer', 'institution', 'supervisor']:
                    if not profile.is_approved:
                        messages.warning(request, 'Your account is pending admin approval. You will be notified via email once approved.')
                        return redirect('homepage:home')
                
                if profile.role == 'supervisor':
                    return redirect('supervisor:dashboard')
                elif profile.role == 'employer':
                    return redirect('employer:dashboard')
                elif profile.role == 'student':
                    if not profile.is_verified:
                        messages.warning(request, 'Please verify your email first. Check your inbox for the verification link.')
                    return redirect('student_dashboard:dashboard')
                elif profile.role == 'institution':
                    return redirect('institution:dashboard')
                else:
                    return redirect('homepage:home')
            except UserProfile.DoesNotExist:
                profile = UserProfile.objects.create(user=user)
                return redirect('users:profile_edit')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'users/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been signed out.')
    return redirect('homepage:home')


@csrf_protect
@ensure_csrf_cookie
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        role = request.POST.get('role')
        
        if not username or not email or not password or not role:
            messages.error(request, 'All fields are required.')
            return render(request, 'users/signup.html')
        
        if password != password2:
            messages.error(request, 'Passwords do not match.')
            return render(request, 'users/signup.html')
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'users/signup.html')
        
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
            return render(request, 'users/signup.html')
        
        user = User.objects.create_user(username=username, email=email, password=password)
        
        profile, created = UserProfile.objects.get_or_create(user=user)
        profile.role = role
        profile.is_approved = False
        profile.is_profile_complete = False
        
        verification_token = secrets.token_urlsafe(32)
        profile.verification_token = verification_token
        profile.save()
        
        if role == 'student':
            verification_link = request.build_absolute_uri(
                reverse('users:verify_email') + f'?token={verification_token}'
            )
            
            html_message = f'''
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; background-color: #f4f6fb; padding: 40px; }}
                    .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .header h1 {{ color: #1a1a2e; font-size: 24px; }}
                    .btn {{ display: inline-block; padding: 14px 32px; background: #4f46e5; color: white; text-decoration: none; border-radius: 40px; font-weight: 600; }}
                    .footer {{ margin-top: 30px; text-align: center; color: #888; font-size: 14px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🎓 Commercial-Grade AI-Powered</h1>
                        <h2 style="color: #0b1a33;">Internship Management System</h2>
                    </div>
                    
                    <h3>Hello {username},</h3>
                    
                    <p>Thank you for registering as a Student.</p>
                    
                    <p>Please click the button below to verify your email address:</p>
                    
                    <div style="text-align: center; margin: 30px 0;">
                        <a href="{verification_link}" class="btn">Verify Email Address</a>
                    </div>
                    
                    <p>If you didn't create an account, please ignore this email.</p>
                    
                    <div class="footer">
                        <p>© 2024 Commercial-Grade AI-Powered Internship Management System. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            '''
            
            send_mail(
                subject='Verify Your Email - Internship Management System',
                message=f'Hello {username},\n\nPlease verify your email by clicking this link: {verification_link}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                html_message=html_message,
                fail_silently=False,
            )
            
            messages.success(request, 'Account created! Please check your email to verify your account.')
            return render(request, 'users/verification_pending.html', {'user': user})
        
        elif role == 'admin':
            profile.is_approved = True
            profile.is_verified = True
            profile.email_verified = True
            profile.save()
            
            user.is_superuser = True
            user.is_staff = True
            user.save()
            
            login(request, user)
            messages.success(request, f'Welcome {username}! You have full admin access.')
            return redirect('admin_dashboard:dashboard')
        
        else:
            admin_users = User.objects.filter(is_superuser=True)
            admin_emails = list(admin_users.values_list('email', flat=True)) if admin_users.exists() else [settings.ADMIN_EMAIL]
            
            admin_link = request.build_absolute_uri('/admin/')
            approval_link = request.build_absolute_uri(reverse('admin_dashboard:approve_user', args=[user.id]))
            reject_link = request.build_absolute_uri(reverse('admin_dashboard:reject_user', args=[user.id]))
            
            html_message = f'''
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; background-color: #f4f6fb; padding: 40px; }}
                    .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .header h1 {{ color: #1a1a2e; font-size: 24px; }}
                    .badge {{ display: inline-block; background: #fef2f2; color: #dc2626; padding: 4px 12px; border-radius: 20px; font-weight: 600; font-size: 14px; }}
                    .btn {{ display: inline-block; padding: 12px 24px; background: #4f46e5; color: white; text-decoration: none; border-radius: 40px; font-weight: 600; margin: 5px; }}
                    .btn-approve {{ background: #22c55e; }}
                    .btn-reject {{ background: #ef4444; }}
                    .footer {{ margin-top: 30px; text-align: center; color: #888; font-size: 14px; }}
                    .info-box {{ background: #f7f9fc; padding: 20px; border-radius: 12px; margin: 20px 0; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🔔 New Registration Pending Approval</h1>
                        <p style="color: #888;">Commercial-Grade AI-Powered Internship Management System</p>
                    </div>
                    
                    <h3>Dear Admin,</h3>
                    
                    <p>A new user has registered on the platform and needs your approval.</p>
                    
                    <div class="info-box">
                        <p><strong>👤 Username:</strong> {username}</p>
                        <p><strong>📧 Email:</strong> {email}</p>
                        <p><strong>🎯 Role:</strong> <span class="badge">{role.capitalize()}</span></p>
                    </div>
                    
                    <p><strong>Action Required:</strong></p>
                    <p>Please approve or reject this registration:</p>
                    
                    <div style="text-align: center; margin: 25px 0;">
                        <a href="{approval_link}" class="btn btn-approve">✅ Approve</a>
                        <a href="{reject_link}" class="btn btn-reject">❌ Reject</a>
                    </div>
                    
                    <p style="text-align: center;">Or go to the admin panel:</p>
                    <div style="text-align: center;">
                        <a href="{admin_link}" class="btn">Go to Admin Panel</a>
                    </div>
                    
                    <div class="footer">
                        <p>This is an automated notification. Please do not reply to this email.</p>
                        <p>© 2024 Commercial-Grade AI-Powered Internship Management System. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            '''
            
            send_mail(
                subject=f'New {role.capitalize()} Registration - Action Required',
                message=f'New {role} registration pending approval.\nUsername: {username}\nEmail: {email}\n\nApprove: {approval_link}\nReject: {reject_link}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=admin_emails,
                html_message=html_message,
                fail_silently=False,
            )
            
            send_mail(
                subject='Registration Pending Approval',
                message=f'''
Hello {username},

Thank you for registering as a {role} on the Commercial-Grade AI-Powered Internship Management System.

Your account is pending approval from an administrator. You will receive a confirmation email once your account has been verified.

Thank you for your patience.

Best regards,
Internship Management Team
''',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            
            messages.success(request, f'Account created! An administrator will verify your {role} account shortly.')
            return render(request, 'users/verification_pending.html', {'user': user})
    
    return render(request, 'users/signup.html')


def verification_pending(request):
    return render(request, 'users/verification_pending.html')


def verify_email(request):
    token = request.GET.get('token')
    
    try:
        profile = UserProfile.objects.get(verification_token=token, is_verified=False)
        profile.is_verified = True
        profile.email_verified = True
        profile.verified_at = timezone.now()
        profile.save()
        
        messages.success(request, 'Email verified successfully! Please complete your profile.')
        return redirect('users:profile_edit')
    except UserProfile.DoesNotExist:
        messages.error(request, 'Invalid or expired verification token.')
        return redirect('users:login')


@login_required
def profile(request):
    profile = request.user.profile
    context = {
        'profile': profile,
        'user': request.user,
    }
    return render(request, 'users/profile.html', context)


@csrf_protect
@login_required
def edit_profile(request):
    profile = request.user.profile
    
    if request.method == 'POST':
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        profile.phone = request.POST.get('phone', profile.phone)
        profile.location = request.POST.get('location', profile.location)
        profile.bio = request.POST.get('bio', profile.bio)
        
        skills = request.POST.get('skills', '')
        if skills:
            profile.skills = [s.strip() for s in skills.split(',') if s.strip()]
        else:
            profile.skills = []
        
        profile.is_profile_complete = True
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('users:profile')
    
    context = {
        'profile': profile,
        'user': request.user,
    }
    return render(request, 'users/profile_edit.html', context)


@csrf_protect
@login_required
def update_profile(request):
    if request.method == 'POST':
        user = request.user
        profile = user.profile
        
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        profile.phone = request.POST.get('phone', profile.phone)
        profile.location = request.POST.get('location', profile.location)
        profile.bio = request.POST.get('bio', profile.bio)
        
        skills = request.POST.get('skills', '')
        if skills:
            profile.skills = [s.strip() for s in skills.split(',') if s.strip()]
        else:
            profile.skills = []
        
        profile.is_profile_complete = True
        profile.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('users:profile')
    
    return redirect('users:profile')


def choose_registration(request):
    return render(request, 'users/choose_registration.html')


def register_student(request):
    if request.method == 'POST':
        messages.success(request, 'Student registration submitted!')
        return redirect('users:login')
    return render(request, 'users/register_student.html')


def register_employer(request):
    if request.method == 'POST':
        messages.success(request, 'Employer registration submitted!')
        return redirect('users:login')
    return render(request, 'users/register_employer.html')


def register_institution(request):
    if request.method == 'POST':
        messages.success(request, 'Institution registration submitted!')
        return redirect('users:login')
    return render(request, 'users/register_institution.html')