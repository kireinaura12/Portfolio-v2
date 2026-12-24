from django.contrib import admin

from main.models import (
    Education,
    EducationImage,
    Experience,
    ExperienceImage,
    Projects,
    SiteSetting,
    Skill,
)


class ExperienceImageInline(admin.TabularInline):
    model = ExperienceImage
    extra = 1


class EducationImageInline(admin.TabularInline):
    model = EducationImage
    extra = 1


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "started_at", "ended_at")
    list_filter = ("category",)
    search_fields = ("title", "description")
    inlines = [ExperienceImageInline]


@admin.register(Projects)
class ProjectsAdmin(admin.ModelAdmin):
    list_display = ("title", "project_date", "tech_stack")
    search_fields = ("title", "description", "tech_stack")


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("institution", "major", "start_year", "end_year")
    inlines = [EducationImageInline]


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "created_at")
    search_fields = ("name",)


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ("__str__", "cv_url")

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()
