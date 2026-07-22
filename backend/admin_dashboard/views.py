from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from django.core.mail import send_mail, EmailMultiAlternatives
from django.conf import settings
from django.urls import reverse
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from users.models import UserProfile
from internships.models import Internship
from applications.models import Application
from chat.models import Notification, Announcement, ChatRoom, Message
import json


@staff_member_required
def admin_dashboard(request):
    pending_users = UserProfile.objects.filter(
        is_approved=False
    ).exclude(
        role='student'
    ).exclude(
        role='admin'
    ).select_related('user')
    
    pending_count = pending_users.count()
    
    total_users = User.objects.count()
    total_students = UserProfile.objects.filter(role='student').count()
    total_employers = UserProfile.objects.filter(role='employer').count()
    total_institutions = UserProfile.objects.filter(role='institution').count()
    total_supervisors = UserProfile.objects.filter(role='supervisor').count()
    total_coordinators = UserProfile.objects.filter(role='coordinator').count()
    
    total_internships = Internship.objects.count()
    active_internships = Internship.objects.filter(is_active=True).count()
    closed_internships = Internship.objects.filter(is_active=False).count()
    
    total_applications = Application.objects.count()
    pending_applications = Application.objects.filter(status='pending').count()
    shortlisted = Application.objects.filter(status='shortlisted').count()
    interviews = Application.objects.filter(status='interview').count()
    
    unread_notifications = Notification.objects.filter(recipient=request.user, is_read=False).count()
    recent_pending = pending_users[:5]
    
    announcements = Announcement.objects.filter(is_active=True)[:5]
    
    context = {
        'pending_users': pending_users,
        'pending_count': pending_count,
        'recent_pending': recent_pending,
        'total_users': total_users,
        'total_students': total_students,
        'total_employers': total_employers,
        'total_institutions': total_institutions,
        'total_supervisors': total_supervisors,
        'total_coordinators': total_coordinators,
        'total_internships': total_internships,
        'active_internships': active_internships,
        'closed_internships': closed_internships,
        'total_applications': total_applications,
        'pending_applications': pending_applications,
        'shortlisted': shortlisted,
        'interviews': interviews,
        'unread_notifications': unread_notifications,
        'announcements': announcements,
        'now': timezone.now(),
    }
    
    return render(request, 'admin_dashboard/dashboard.html', context)


@staff_member_required
def user_management(request):
    users = User.objects.all().select_related('profile').order_by('-date_joined')
    
    pending_users = []
    approved_users = []
    
    for user in users:
        if hasattr(user, 'profile'):
            if not user.profile.is_approved and user.profile.role not in ['student', 'admin']:
                pending_users.append(user)
            else:
                approved_users.append(user)
        else:
            approved_users.append(user)
    
    context = {
        'users': users,
        'pending_users': pending_users,
        'approved_users': approved_users,
        'pending_count': len(pending_users),
    }
    return render(request, 'admin_dashboard/user_management.html', context)


@staff_member_required
def approve_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, f'User with ID {user_id} does not exist.')
        return redirect('admin_dashboard:user_management')
    
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        messages.error(request, f'Profile for user {user.username} does not exist.')
        return redirect('admin_dashboard:user_management')
    
    if profile.is_approved:
        messages.warning(request, f'{user.username} is already approved.')
        return redirect('admin_dashboard:user_management')
    
    profile.is_approved = True
    profile.is_verified = True
    profile.approved_at = timezone.now()
    profile.approved_by = request.user
    profile.save()
    
    login_link = request.build_absolute_uri(reverse('users:login'))
    
    html_message = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f6fb; padding: 40px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .header h1 {{ color: #1a1a2e; font-size: 24px; }}
            .btn {{ display: inline-block; padding: 14px 32px; background: #22c55e; color: white; text-decoration: none; border-radius: 40px; font-weight: 600; }}
            .footer {{ margin-top: 30px; text-align: center; color: #888; font-size: 14px; }}
            .info-box {{ background: #f7f9fc; padding: 15px; border-radius: 8px; margin: 15px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>✅ Account Approved!</h1>
                <p style="color: #888;">Commercial-Grade AI-Powered Internship Management System</p>
            </div>
            
            <h3>Hello {user.username},</h3>
            
            <p>Great news! Your account as a <strong>{profile.get_role_display()}</strong> has been approved by an administrator.</p>
            
            <p>You can now log in and access your dashboard.</p>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="{login_link}" class="btn">Login to Your Account</a>
            </div>
            
            <div class="info-box">
                <p><strong>Login Details:</strong></p>
                <p>Username: <strong>{user.username}</strong></p>
                <p>Role: <strong>{profile.get_role_display()}</strong></p>
            </div>
            
            <p>Thank you for joining our platform!</p>
            
            <div class="footer">
                <p>© 2024 Commercial-Grade AI-Powered Internship Management System. All rights reserved.</p>
                <p style="font-size: 12px;">This is an automated message. Please do not reply to this email.</p>
            </div>
        </div>
    </body>
    </html>
    '''
    
    try:
        send_mail(
            subject='✅ Your Account Has Been Approved!',
            message=f'Hello {user.username},\n\nGreat news! Your account has been approved.\n\nLogin here: {login_link}\n\nUsername: {user.username}\nRole: {profile.get_role_display()}\n\nThank you!',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            html_message=html_message,
            fail_silently=False,
        )
        messages.success(request, f'✅ {user.username} has been approved! An email notification has been sent.')
    except Exception as e:
        messages.warning(request, f'✅ {user.username} has been approved! But email could not be sent: {str(e)}')
    
    return redirect('admin_dashboard:user_management')


@staff_member_required
def reject_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        messages.error(request, f'User with ID {user_id} does not exist.')
        return redirect('admin_dashboard:user_management')
    
    try:
        profile = UserProfile.objects.get(user=user)
    except UserProfile.DoesNotExist:
        messages.error(request, f'Profile for user {user.username} does not exist.')
        return redirect('admin_dashboard:user_management')
    
    username = user.username
    email = user.email
    role = profile.get_role_display()
    
    html_message = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; background-color: #f4f6fb; padding: 40px; }}
            .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
            .header {{ text-align: center; margin-bottom: 30px; }}
            .header h1 {{ color: #dc2626; font-size: 24px; }}
            .footer {{ margin-top: 30px; text-align: center; color: #888; font-size: 14px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>❌ Account Registration Update</h1>
                <p style="color: #888;">Commercial-Grade AI-Powered Internship Management System</p>
            </div>
            
            <h3>Hello {username},</h3>
            
            <p>Thank you for your interest in our platform.</p>
            
            <p>Unfortunately, your account registration as a <strong>{role}</strong> has been declined.</p>
            
            <p>If you believe this is an error, please contact support.</p>
            
            <div class="footer">
                <p>© 2024 Commercial-Grade AI-Powered Internship Management System. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    '''
    
    try:
        send_mail(
            subject='Account Registration Update',
            message=f'Hello {username},\n\nYour registration as a {role} has been declined.\n\nIf you believe this is an error, please contact support.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            html_message=html_message,
            fail_silently=False,
        )
    except Exception as e:
        messages.warning(request, f'Email could not be sent: {str(e)}')
    
    user.delete()
    
    messages.success(request, f'❌ {username} has been rejected and removed.')
    return redirect('admin_dashboard:user_management')


@staff_member_required
def delete_user(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        username = user.username
        user.delete()
        messages.success(request, f'🗑️ User {username} has been deleted.')
    except User.DoesNotExist:
        messages.error(request, f'User with ID {user_id} does not exist.')
    
    return redirect('admin_dashboard:user_management')


@staff_member_required
def toggle_user_status(request, user_id):
    try:
        user = User.objects.get(id=user_id)
        user.is_active = not user.is_active
        user.save()
        status = "activated" if user.is_active else "deactivated"
        messages.success(request, f'User {user.username} has been {status}.')
    except User.DoesNotExist:
        messages.error(request, f'User with ID {user_id} does not exist.')
    
    return redirect('admin_dashboard:user_management')


@staff_member_required
def notifications_api(request):
    from django.http import JsonResponse
    
    pending_users = UserProfile.objects.filter(
        is_approved=False
    ).exclude(
        role='student'
    ).exclude(
        role='admin'
    ).select_related('user')
    
    unread_notifications = Notification.objects.filter(
        recipient=request.user, 
        is_read=False
    ).order_by('-created_at')[:10]
    
    pending_count = pending_users.count()
    
    notifications = []
    
    for profile in pending_users[:5]:
        notifications.append({
            'id': f'user_{profile.id}',
            'title': f'New {profile.role.capitalize()} Registration',
            'message': f'{profile.user.username} ({profile.user.email}) needs approval',
            'created_at': profile.created_at.strftime('%Y-%m-%d %H:%M'),
            'link': '/admin-dashboard/users/'
        })
    
    for notif in unread_notifications[:5]:
        notifications.append({
            'id': f'notif_{notif.id}',
            'title': notif.title,
            'message': notif.message,
            'created_at': notif.created_at.strftime('%Y-%m-%d %H:%M'),
            'link': notif.link or '#'
        })
    
    return JsonResponse({
        'count': pending_count + unread_notifications.count(),
        'notifications': notifications[:10]
    })


@staff_member_required
def announcement_list(request):
    announcements = Announcement.objects.all().order_by('-is_pinned', '-created_at')
    context = {
        'announcements': announcements,
    }
    return render(request, 'admin_dashboard/announcements.html', context)


@staff_member_required
def create_announcement(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        content = request.POST.get('content')
        announcement_type = request.POST.get('announcement_type', 'general')
        is_pinned = request.POST.get('is_pinned') == 'on'
        send_email = request.POST.get('send_email') == 'on'
        
        if not title or not content:
            messages.error(request, 'Title and content are required.')
            return redirect('admin_dashboard:announcements')
        
        announcement = Announcement.objects.create(
            title=title,
            content=content,
            announcement_type=announcement_type,
            created_by=request.user,
            is_pinned=is_pinned,
            is_active=True
        )
        
        site_url = request.build_absolute_uri('/')
        announcement_url = request.build_absolute_uri('/announcements/')
        
        all_users = User.objects.all()
        for user in all_users:
            if user != request.user:
                Notification.objects.create(
                    recipient=user,
                    sender=request.user,
                    title=f'📢 New Announcement: {title}',
                    message=content[:200],
                    notification_type='announcement',
                    link='/announcements/'
                )
        
        if send_email:
            email_sent_count = 0
            for user in all_users:
                if user != request.user and user.email:
                    try:
                        html_content = f'''
                        <!DOCTYPE html>
                        <html>
                        <head>
                            <style>
                                body {{ font-family: Arial, sans-serif; background-color: #f4f6fb; padding: 40px; }}
                                .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 40px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
                                .header {{ text-align: center; margin-bottom: 30px; }}
                                .header h1 {{ color: #1a1a2e; font-size: 24px; }}
                                .badge {{ display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px; }}
                                .btn {{ display: inline-block; padding: 14px 32px; background: #4f46e5; color: white; text-decoration: none; border-radius: 40px; font-weight: 600; }}
                                .footer {{ margin-top: 30px; text-align: center; color: #888; font-size: 14px; }}
                                .content {{ margin: 20px 0; line-height: 1.8; }}
                            </style>
                        </head>
                        <body>
                            <div class="container">
                                <div class="header">
                                    <h1>📢 New Announcement</h1>
                                    <p style="color: #888;">Commercial-Grade AI-Powered Internship Management System</p>
                                </div>
                                
                                <div style="margin-bottom: 20px;">
                                    <span class="badge" style="background: #f3f4f6; color: #6b7280;">{announcement.get_announcement_type_display()}</span>
                                </div>
                                
                                <h2 style="color: #0b1a33;">{title}</h2>
                                
                                <div class="content">{content}</div>
                                
                                <div style="text-align: center; margin: 30px 0;">
                                    <a href="{announcement_url}" class="btn">View All Announcements</a>
                                </div>
                                
                                <div class="footer">
                                    <p>You are receiving this email because you are registered on our platform.</p>
                                    <p>© 2024 Commercial-Grade AI-Powered Internship Management System. All rights reserved.</p>
                                </div>
                            </div>
                        </body>
                        </html>
                        '''
                        
                        plain_message = strip_tags(html_content)
                        
                        send_mail(
                            subject=f'📢 {title}',
                            message=plain_message,
                            from_email=settings.DEFAULT_FROM_EMAIL,
                            recipient_list=[user.email],
                            html_message=html_content,
                            fail_silently=False,
                        )
                        email_sent_count += 1
                    except Exception as e:
                        print(f"Failed to send email to {user.email}: {str(e)}")
            
            messages.success(request, f'✅ Announcement "{title}" created! Sent to {email_sent_count} users via email.')
        else:
            messages.success(request, f'✅ Announcement "{title}" created and sent to all users via notifications!')
        
        return redirect('admin_dashboard:announcements')
    
    return redirect('admin_dashboard:announcements')


@staff_member_required
def delete_announcement(request, announcement_id):
    announcement = get_object_or_404(Announcement, id=announcement_id)
    
    if request.method == 'POST':
        title = announcement.title
        announcement.delete()
        messages.success(request, f'Announcement "{title}" deleted successfully!')
        return redirect('admin_dashboard:announcements')
    
    return redirect('admin_dashboard:announcements')


@staff_member_required
def toggle_announcement(request, announcement_id):
    announcement = get_object_or_404(Announcement, id=announcement_id)
    
    if request.method == 'POST':
        announcement.is_active = not announcement.is_active
        announcement.save()
        status = "activated" if announcement.is_active else "deactivated"
        messages.success(request, f'Announcement "{announcement.title}" {status}!')
        return redirect('admin_dashboard:announcements')
    
    return redirect('admin_dashboard:announcements')


def view_announcements(request):
    announcements = Announcement.objects.filter(is_active=True).order_by('-is_pinned', '-created_at')
    context = {
        'announcements': announcements,
    }
    return render(request, 'announcements/list.html', context)