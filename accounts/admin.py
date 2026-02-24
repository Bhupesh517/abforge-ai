from django.contrib import admin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan_type', 'ai_calls_today', 'xp_points', 'streak_count')
    search_fields = ('user__username',)
    list_filter = ('plan_type',)


from .models import AIUsageLog, AICache


@admin.register(AIUsageLog)
class AIUsageLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'feature', 'prompt_length', 'response_length', 'created_at')
    list_filter = ('feature',)
    search_fields = ('user__username',)


@admin.register(AICache)
class AICacheAdmin(admin.ModelAdmin):
    list_display = ('prompt_hash', 'created_at')