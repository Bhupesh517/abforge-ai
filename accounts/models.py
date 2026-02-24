from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    PLAN_CHOICES = (
        ('free', 'Free'),
        ('premium', 'Premium'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    plan_type = models.CharField(max_length=20, choices=PLAN_CHOICES, default='free')

    ai_calls_today = models.IntegerField(default=0)
    daily_mcq_calls = models.IntegerField(default=0)
    daily_coding_calls = models.IntegerField(default=0)
    daily_interview_calls = models.IntegerField(default=0)
    weekly_quickprep_calls = models.IntegerField(default=0)

    xp_points = models.IntegerField(default=0)
    streak_count = models.IntegerField(default=0)

    last_ai_call = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.user.username
    

from django.db.models.signals import post_save
from django.dispatch import receiver


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)



class AIUsageLog(models.Model):
    FEATURE_CHOICES = (
        ('mcq', 'MCQ'),
        ('coding', 'Coding'),
        ('interview', 'Interview'),
        ('resume', 'Resume'),
        ('quickprep', 'QuickPrep'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    feature = models.CharField(max_length=50, choices=FEATURE_CHOICES)
    prompt_length = models.IntegerField(default=0)
    response_length = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.feature}"
    

class AICache(models.Model):
    prompt_hash = models.CharField(max_length=64, unique=True)
    response_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.prompt_hash
    



from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserSubscription(models.Model):

    PLAN_CHOICES = [
        ("free", "Free"),
        ("premium", "Premium"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES, default="free")
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(null=True, blank=True)

    def is_active(self):
        if self.plan == "premium" and self.end_date:
            return self.end_date > timezone.now()
        return self.plan == "free"

    def __str__(self):
        return f"{self.user.username} - {self.plan}"