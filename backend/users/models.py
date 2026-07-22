from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('employer', 'Employer'),
        ('institution', 'Institution'),
        ('supervisor', 'Supervisor'),
        ('coordinator', 'Coordinator'),
        ('admin', 'Admin'),
    ]
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not', 'Prefer not to say'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    
    # Basic Information
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone = models.CharField(max_length=20, blank=True, null=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    # Personal Details
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    nationality = models.CharField(max_length=100, blank=True, null=True)
    
    # Contact Information
    alternative_email = models.EmailField(blank=True, null=True)
    secondary_phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    county = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, default='Kenya')
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    
    # Professional Information
    title = models.CharField(max_length=200, blank=True, null=True)
    department = models.CharField(max_length=200, blank=True, null=True)
    organization_name = models.CharField(max_length=200, blank=True, null=True)
    organization_type = models.CharField(max_length=50, blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True, null=True)
    years_of_experience = models.IntegerField(default=0)
    
    # Student Specific
    student_id = models.CharField(max_length=50, blank=True, null=True)
    institution = models.CharField(max_length=200, blank=True, null=True)
    course = models.CharField(max_length=200, blank=True, null=True)
    faculty = models.CharField(max_length=200, blank=True, null=True)
    year_of_study = models.IntegerField(default=1)
    semester = models.IntegerField(default=1)
    admission_number = models.CharField(max_length=50, blank=True, null=True)
    registration_number = models.CharField(max_length=50, blank=True, null=True)
    expected_graduation = models.DateField(blank=True, null=True)
    current_gpa = models.DecimalField(max_digits=4, decimal_places=2, default=0.00)
    
    # Employer Specific
    company_name = models.CharField(max_length=200, blank=True, null=True)
    company_registration = models.CharField(max_length=100, blank=True, null=True)
    position = models.CharField(max_length=200, blank=True, null=True)
    employee_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Institution Specific
    institution_code = models.CharField(max_length=50, blank=True, null=True)
    institution_type = models.CharField(max_length=50, blank=True, null=True)
    
    # Supervisor Specific
    supervisor_id = models.CharField(max_length=50, blank=True, null=True)
    specialization = models.CharField(max_length=200, blank=True, null=True)
    
    # Skills & Competencies
    skills = models.JSONField(default=list, blank=True)
    competencies = models.JSONField(default=list, blank=True)
    languages = models.JSONField(default=list, blank=True)
    certifications = models.JSONField(default=list, blank=True)
    
    # Profile Media
    profile_image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    cover_letter = models.FileField(upload_to='cover_letters/', blank=True, null=True)
    academic_transcript = models.FileField(upload_to='transcripts/', blank=True, null=True)
    id_document = models.FileField(upload_to='id_documents/', blank=True, null=True)
    
    # Social Links
    linkedin = models.URLField(blank=True, null=True)
    github = models.URLField(blank=True, null=True)
    twitter = models.URLField(blank=True, null=True)
    facebook = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    portfolio = models.URLField(blank=True, null=True)
    
    # Preferences
    preferred_work_mode = models.CharField(max_length=20, choices=[
        ('onsite', 'Onsite'),
        ('remote', 'Remote'),
        ('hybrid', 'Hybrid'),
    ], default='onsite')
    preferred_industries = models.JSONField(default=list, blank=True)
    preferred_locations = models.JSONField(default=list, blank=True)
    job_alerts = models.BooleanField(default=True)
    newsletter_subscribed = models.BooleanField(default=False)
    
    # Verification & Status
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    is_profile_complete = models.BooleanField(default=False)
    verification_status = models.CharField(max_length=20, default='pending', choices=[
        ('pending', 'Pending'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ])
    profile_completion = models.IntegerField(default=0)
    
    # Approval Fields
    is_approved = models.BooleanField(default=False)
    approved_at = models.DateTimeField(blank=True, null=True)
    approved_by = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_users')
    
    # Verification Fields
    verification_token = models.CharField(max_length=100, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    verification_sent_at = models.DateTimeField(blank=True, null=True)
    verified_at = models.DateTimeField(blank=True, null=True)
    
    # AI Scores
    ai_match_score = models.IntegerField(default=0)
    employability_score = models.IntegerField(default=0)
    resume_score = models.IntegerField(default=0)
    ats_compatibility = models.IntegerField(default=0)
    
    # Timestamps
    last_activity = models.DateTimeField(auto_now=True)
    last_login = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    def get_full_name(self):
        return self.user.get_full_name() or self.user.username
    
    def is_student(self):
        return self.role == 'student'
    
    def is_employer(self):
        return self.role == 'employer'
    
    def is_institution(self):
        return self.role == 'institution'
    
    def is_supervisor(self):
        return self.role == 'supervisor'
    
    def is_coordinator(self):
        return self.role == 'coordinator'
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_verified_user(self):
        return self.is_verified and self.email_verified
    
    def is_approved_user(self):
        return self.is_approved


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()