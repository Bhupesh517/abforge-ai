'''from django.contrib import admin
from .models import Skill, UserSkill


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ('name', 'category')
    search_fields = ('name',)
    list_filter = ('category',)


@admin.register(UserSkill)
class UserSkillAdmin(admin.ModelAdmin):
    list_display = ('user', 'skill')'''


from django.contrib import admin
from .models import SkillCategory, Skill, SkillSet

admin.site.register(SkillCategory)
admin.site.register(Skill)
admin.site.register(SkillSet)