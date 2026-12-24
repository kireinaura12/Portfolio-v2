from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from main.forms import (
    ExperienceForm,
    ProjectForm,
    SiteSettingForm,
    SkillForm,
    SuperuserLoginForm,
)
from main.models import Education, Experience, Projects, SiteSetting, Skill

NAME = "Kireina Naura Alifa"


# ---------------------------------------------------------------------------
# Superuser access
# ---------------------------------------------------------------------------
def is_owner(user):
    return user.is_authenticated and user.is_superuser


def superuser_required(view_func):
    """Returns 404 to non-superusers instead of redirecting to login, so the
    private login URL is never leaked through a redirect."""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not is_owner(request.user):
            raise Http404
        return view_func(request, *args, **kwargs)
    return wrapper


# ---------------------------------------------------------------------------
# Public pages
# ---------------------------------------------------------------------------
def show_main(request):
    context = {
        "name": NAME,
        "bio": (
            "Hi! I'm a second-year student with a growing interest in Product Management "
            "and Data Science. I actively explore other areas of computer science through "
            "bootcamps, and enjoy collaborating on team-based projects that sharpen my "
            "problem solving and adaptability skills."
        ),
        "educations": Education.objects.prefetch_related("images"),
        "preview_experiences": Experience.objects.prefetch_related("images").order_by("-started_at")[:3],
        "preview_projects": Projects.objects.prefetch_related("skills").order_by("-project_date")[:3],
        "skill_list": Skill.objects.all(),
        "cv_url": SiteSetting.load().cv_url,
    }
    return render(request, "index.html", context)


def show_projects(request):
    projects = list(Projects.objects.prefetch_related("skills").order_by("-project_date", "title"))
    context = {
        "name": NAME,
        "projects": projects,
    }
    if is_owner(request.user):
        context["add_form"] = ProjectForm(auto_id="add_project_%s")
        for project in projects:
            project.edit_form = ProjectForm(instance=project, auto_id=f"edit_project_{project.pk}_%s")
    return render(request, "projects.html", context)


def show_experience(request):
    experiences = list(Experience.objects.prefetch_related("images").order_by("-started_at"))
    context = {
        "name": NAME,
        "experiences": experiences,
    }
    if is_owner(request.user):
        context["add_form"] = ExperienceForm(auto_id="add_experience_%s")
        for experience in experiences:
            experience.edit_form = ExperienceForm(instance=experience, auto_id=f"edit_experience_{experience.pk}_%s")
    return render(request, "experience.html", context)


# ---------------------------------------------------------------------------
# Admin mode: Projects
# ---------------------------------------------------------------------------
@superuser_required
def create_project(request):
    form = ProjectForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "New project added successfully!")
        return redirect("main:show_projects")
    return render(request, "projects_form.html", {"name": NAME, "form": form})


@superuser_required
def update_project(request, project_id):
    project = get_object_or_404(Projects, pk=project_id)
    form = ProjectForm(request.POST or None, request.FILES or None, instance=project)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Project updated successfully!")
        return redirect("main:show_projects")
    return render(request, "projects_form.html", {"name": NAME, "form": form, "project": project})


@superuser_required
@require_POST
def delete_project(request, project_id):
    get_object_or_404(Projects, pk=project_id).delete()
    messages.success(request, "Project deleted successfully!")
    return redirect("main:show_projects")


# ---------------------------------------------------------------------------
# Admin mode: Experience
# ---------------------------------------------------------------------------
@superuser_required
def create_experience(request):
    form = ExperienceForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "New experience added successfully!")
        return redirect("main:show_experience")
    return render(request, "experience_form.html", {"name": NAME, "form": form})


@superuser_required
def update_experience(request, experience_id):
    experience = get_object_or_404(Experience, pk=experience_id)
    form = ExperienceForm(request.POST or None, request.FILES or None, instance=experience)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Experience updated successfully!")
        return redirect("main:show_experience")
    return render(request, "experience_form.html", {"name": NAME, "form": form, "experience": experience})


@superuser_required
@require_POST
def delete_experience(request, experience_id):
    get_object_or_404(Experience, pk=experience_id).delete()
    messages.success(request, "Experience deleted successfully!")
    return redirect("main:show_experience")


# ---------------------------------------------------------------------------
# Admin mode: Skills (superuser only; visitors see skills on Profile)
# ---------------------------------------------------------------------------
@superuser_required
def show_skills(request):
    skills = list(Skill.objects.all())
    for skill in skills:
        skill.edit_form = SkillForm(instance=skill, auto_id=f"edit_skill_{skill.pk}_%s")
    context = {
        "name": NAME,
        "skills": skills,
        "add_form": SkillForm(auto_id="add_skill_%s"),
    }
    return render(request, "skills.html", context)


@superuser_required
def create_skill(request):
    form = SkillForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "New skill added successfully!")
        return redirect("main:show_skills")
    return render(request, "skills_form.html", {"name": NAME, "form": form})


@superuser_required
def update_skill(request, skill_id):
    skill = get_object_or_404(Skill, pk=skill_id)
    form = SkillForm(request.POST or None, request.FILES or None, instance=skill)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Skill updated successfully!")
        return redirect("main:show_skills")
    return render(request, "skills_form.html", {"name": NAME, "form": form, "skill": skill})


@superuser_required
@require_POST
def delete_skill(request, skill_id):
    get_object_or_404(Skill, pk=skill_id).delete()
    messages.success(request, "Skill deleted successfully!")
    return redirect("main:show_skills")


# ---------------------------------------------------------------------------
# Admin mode: CV Link
# ---------------------------------------------------------------------------
@superuser_required
def update_cv(request):
    form = SiteSettingForm(request.POST or None, instance=SiteSetting.load())
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "CV link updated successfully!")
        return redirect("main:show_main")
    return render(request, "cv_form.html", {"name": NAME, "form": form})


# ---------------------------------------------------------------------------
# Auth (no registration; superuser login only at private path)
# ---------------------------------------------------------------------------
def login_user(request):
    if is_owner(request.user):
        return redirect("main:show_main")

    form = SuperuserLoginForm(request, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("main:show_main")

    return render(request, "login.html", {"name": NAME, "form": form})


@require_POST
def logout_user(request):
    logout(request)
    return redirect("main:show_main")
