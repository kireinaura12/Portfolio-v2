from django.conf import settings
from django.urls import path

from main.views import (
    show_main,
    show_experience,
    create_experience,
    update_experience,
    delete_experience,
    show_projects,
    create_project,
    update_project,
    delete_project,
    show_skills,
    create_skill,
    update_skill,
    delete_skill,
    update_cv,
    login_user,
    logout_user,
)

app_name = "main"

urlpatterns = [
    path("", show_main, name="show_main"),

    path("experience/", show_experience, name="show_experience"),
    path("experience/add/", create_experience, name="create_experience"),
    path("experience/<uuid:experience_id>/edit/", update_experience, name="update_experience"),
    path("experience/<uuid:experience_id>/delete/", delete_experience, name="delete_experience"),

    path("projects/", show_projects, name="show_projects"),
    path("projects/add/", create_project, name="create_project"),
    path("projects/<uuid:project_id>/edit/", update_project, name="update_project"),
    path("projects/<uuid:project_id>/delete/", delete_project, name="delete_project"),

    # Halaman skills hanya untuk superuser (pengunjung melihat skill di Profile)
    path("skills/", show_skills, name="show_skills"),
    path("skills/add/", create_skill, name="create_skill"),
    path("skills/<uuid:skill_id>/edit/", update_skill, name="update_skill"),
    path("skills/<uuid:skill_id>/delete/", delete_skill, name="delete_skill"),

    path("cv/edit/", update_cv, name="update_cv"),

    path(f"{settings.LOGIN_PATH}/", login_user, name="login"),
    path("logout/", logout_user, name="logout"),
]