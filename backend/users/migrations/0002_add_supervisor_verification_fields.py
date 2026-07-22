from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.RunSQL(
            sql="""
                UPDATE users_userprofile
                SET
                    country = COALESCE(country, 'Kenya'),
                    years_of_experience = COALESCE(years_of_experience, 0),
                    year_of_study = COALESCE(year_of_study, 1),
                    semester = COALESCE(semester, 1),
                    current_gpa = COALESCE(current_gpa, 0),
                    skills = COALESCE(skills, '[]'),
                    competencies = COALESCE(competencies, '[]'),
                    languages = COALESCE(languages, '[]'),
                    certifications = COALESCE(certifications, '[]'),
                    preferred_work_mode = COALESCE(preferred_work_mode, 'onsite'),
                    preferred_industries = COALESCE(preferred_industries, '[]'),
                    preferred_locations = COALESCE(preferred_locations, '[]'),
                    job_alerts = COALESCE(job_alerts, 1),
                    newsletter_subscribed = COALESCE(newsletter_subscribed, 0),
                    email_verified = COALESCE(email_verified, 0),
                    phone_verified = COALESCE(phone_verified, 0),
                    is_profile_complete = COALESCE(is_profile_complete, 0),
                    verification_status = COALESCE(verification_status, 'pending'),
                    profile_completion = COALESCE(profile_completion, 0),
                    is_approved = COALESCE(is_approved, 0),
                    ai_match_score = COALESCE(ai_match_score, 0),
                    employability_score = COALESCE(employability_score, 0),
                    resume_score = COALESCE(resume_score, 0),
                    ats_compatibility = COALESCE(ats_compatibility, 0),
                    last_activity = COALESCE(last_activity, CURRENT_TIMESTAMP),
                    created_at = COALESCE(created_at, CURRENT_TIMESTAMP),
                    updated_at = COALESCE(updated_at, CURRENT_TIMESTAMP)
            """,
            reverse_sql=migrations.RunSQL.noop,
        ),
        migrations.AddField(
            model_name='userprofile',
            name='verification_token',
            field=models.CharField(blank=True, max_length=100, null=True),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='is_verified',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='verification_sent_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='verified_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='assigned_institution',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='supervisors', to='users.userprofile'),
        ),
        migrations.AddField(
            model_name='userprofile',
            name='assigned_students',
            field=models.ManyToManyField(blank=True, related_name='assigned_supervisors_list', to='users.userprofile'),
        ),
    ]
