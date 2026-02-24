from django.db import models
from django.contrib.auth.models import User


class Resume(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    extracted_text = models.TextField(blank=True)
    is_processed = models.BooleanField(default=False)

    # ✅ NEW FIELD (Day 8)
    ai_analysis = models.TextField(blank=True, null=True) 

    def __str__(self):
        return f"{self.user.username} Resume"




from django.utils import timezone


class AIUsage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    call_count = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} - {self.date}"