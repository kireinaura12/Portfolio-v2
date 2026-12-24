from datetime import date

from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.forms import (
    CheckboxSelectMultiple,
    DateInput,
    FileInput,
    ModelForm,
    Textarea,
    TextInput,
    URLInput,
)
from django.utils.html import strip_tags

from main.models import (
    MAX_IMAGE_MB,
    Experience,
    ExperienceImage,
    Projects,
    SiteSetting,
    Skill,
)

IMAGE_HINT = f"Image formats (JPG, PNG, WEBP). Maximum size {MAX_IMAGE_MB} MB."


class MonthInput(DateInput):
    input_type = "month"

    def __init__(self, attrs=None, format="%Y-%m"):
        super().__init__(attrs=attrs, format=format)


class MonthField(forms.DateField):
    """Accepts YYYY-MM from <input type="month"> (or YYYY-MM-DD) and stores as a DateField."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MonthInput())
        kwargs.setdefault("input_formats", ["%Y-%m", "%Y-%m-%d"])
        super().__init__(*args, **kwargs)


class ProjectForm(ModelForm):
    skills = forms.ModelMultipleChoiceField(
        queryset=Skill.objects.all(),
        required=False,
        widget=CheckboxSelectMultiple(attrs={"class": "skill-checkbox-list"}),
        label="Skills / Tools Used",
        help_text="Select from your existing skills.",
    )
    new_skills = forms.CharField(
        required=False,
        label="Add New Skills (optional)",
        help_text="Separate with commas, e.g., Tailwind, PostgreSQL. New skills are added to your Skills list automatically.",
        widget=TextInput(attrs={"placeholder": "Tailwind, PostgreSQL"}),
    )
    project_date = MonthField(
        label="Project Date (Month & Year)",
        initial=lambda: date.today().replace(day=1),
    )

    class Meta:
        model = Projects
        fields = [
            "title",
            "description",
            "skills",
            "project_url",
            "project_image",
            "project_date",
        ]

        labels = {
            "title": "Project Name",
            "description": "Project Description",
            "project_url": "Project URL",
            "project_image": "Project Image",
        }

        help_texts = {
            "project_image": IMAGE_HINT,
        }

        widgets = {
            "title": TextInput(attrs={"placeholder": "Portfolio Website", "maxlength": 255}),
            "description": Textarea(attrs={"placeholder": "Describe what you built and your role", "rows": 3}),
            "project_url": URLInput(attrs={"placeholder": "https://github.com/username/repo"}),
            "project_image": FileInput(attrs={"accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Always refresh queryset so newly added skills appear immediately
        self.fields["skills"].queryset = Skill.objects.all().order_by("name")

    def clean_title(self):
        title = strip_tags(self.cleaned_data["title"]).strip()
        if not title:
            raise ValidationError("Project name cannot be empty or contain only HTML tags.")
        return title

    def clean_description(self):
        description = strip_tags(self.cleaned_data["description"]).strip()
        if not description:
            raise ValidationError("Description cannot be empty or contain only HTML tags.")
        return description

    def clean_new_skills(self):
        raw = strip_tags(self.cleaned_data.get("new_skills", "")).strip()
        if not raw:
            return []

        names = []
        seen = set()
        for part in raw.split(","):
            name = part.strip()
            if not name:
                continue
            if len(name) > 50:
                raise ValidationError(f"Skill name '{name}' must be 50 characters or fewer.")
            key = name.lower()
            if key not in seen:
                seen.add(key)
                names.append(name)
        return names

    def clean(self):
        cleaned = super().clean()
        selected_skills = cleaned.get("skills")
        new_skill_names = cleaned.get("new_skills") or []
        has_legacy_tech = bool(self.instance.pk and self.instance.tech_stack.strip())

        if not selected_skills and not new_skill_names and not has_legacy_tech:
            self.add_error(
                "new_skills",
                "Select at least one existing skill or add a new skill.",
            )
        return cleaned

    def save(self, commit=True):
        project = super().save(commit=False)
        selected_skills = list(self.cleaned_data.get("skills", []))
        new_skill_names = self.cleaned_data.get("new_skills", [])

        if commit:
            project.save()
            all_skills = list(selected_skills)
            seen_ids = {s.pk for s in all_skills}

            for name in new_skill_names:
                existing = Skill.objects.filter(name__iexact=name).first()
                skill = existing if existing else Skill.objects.create(name=name)
                if skill.pk not in seen_ids:
                    seen_ids.add(skill.pk)
                    all_skills.append(skill)

            project.skills.set(all_skills)
            if all_skills:
                project.tech_stack = ", ".join(s.name for s in all_skills)
                project.save(update_fields=["tech_stack"])

        return project


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """ImageField accepting multiple files at once; clean() returns a list."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"accept": "image/*"}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        clean_one = super().clean
        if isinstance(data, (list, tuple)):
            return [clean_one(item, initial) for item in data]
        return [clean_one(data, initial)]


class ExperienceForm(ModelForm):
    started_at = MonthField(
        label="Start Date (Month & Year)",
        initial=lambda: date.today().replace(day=1),
    )
    ended_at = MonthField(
        required=False,
        label="End Date (leave blank if ongoing)",
    )
    images = MultipleImageField(
        required=False,
        label="Photos (multiple allowed)",
        help_text=IMAGE_HINT + " Photos will appear as a carousel.",
    )
    remove_images = forms.ModelMultipleChoiceField(
        queryset=ExperienceImage.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Experience
        fields = ["title", "description", "category", "started_at", "ended_at"]

        labels = {
            "title": "Experience Title",
            "description": "Description",
            "category": "Category",
        }

        widgets = {
            "title": TextInput(attrs={"placeholder": "Teaching Assistant", "maxlength": 255}),
            "description": Textarea(attrs={"placeholder": "Describe what you worked on", "rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields["remove_images"].queryset = self.instance.images.all()
        else:
            del self.fields["remove_images"]

    def clean_title(self):
        title = strip_tags(self.cleaned_data["title"]).strip()
        if not title:
            raise ValidationError("Experience title cannot be empty or contain only HTML tags.")
        return title

    def clean_description(self):
        description = strip_tags(self.cleaned_data["description"]).strip()
        if not description:
            raise ValidationError("Description cannot be empty or contain only HTML tags.")
        return description

    def clean_images(self):
        files = [f for f in self.cleaned_data.get("images", []) if f]
        for f in files:
            if f.size > MAX_IMAGE_MB * 1024 * 1024:
                raise ValidationError(f"{f.name}: maximum image size is {MAX_IMAGE_MB} MB.")
        return files

    def clean(self):
        cleaned = super().clean()
        started_at = cleaned.get("started_at")
        ended_at = cleaned.get("ended_at")
        if started_at and ended_at and ended_at < started_at:
            self.add_error("ended_at", "End date cannot be earlier than start date.")
        return cleaned

    def save(self, commit=True):
        experience = super().save(commit=commit)
        if commit:
            for image in self.cleaned_data.get("remove_images", []):
                image.delete()
            for f in self.cleaned_data.get("images", []):
                ExperienceImage.objects.create(experience=experience, image=f)
        return experience


class SkillForm(ModelForm):
    class Meta:
        model = Skill
        fields = ["name", "img_skill"]

        labels = {
            "name": "Skill Name",
            "img_skill": "Skill Logo",
        }

        help_texts = {
            "img_skill": IMAGE_HINT,
        }

        widgets = {
            "name": TextInput(attrs={"placeholder": "Python"}),
            "img_skill": FileInput(attrs={"accept": "image/*"}),
        }

    def clean_name(self):
        name = strip_tags(self.cleaned_data["name"]).strip()
        if not name:
            raise ValidationError("Skill name cannot be empty or contain only HTML tags.")
        existing = Skill.objects.filter(name__iexact=name)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise ValidationError(f"Skill '{name}' already exists.")
        return name


class SiteSettingForm(ModelForm):
    class Meta:
        model = SiteSetting
        fields = ["cv_url"]
        labels = {"cv_url": "CV Link"}
        widgets = {
            "cv_url": URLInput(attrs={"placeholder": "https://drive.google.com/file/d/..."}),
        }


class SuperuserLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise ValidationError("This account does not have access.", code="no_access")
