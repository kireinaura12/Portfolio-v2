from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from django.forms import (
    DateInput,
    DateTimeInput,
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

IMAGE_HINT = f"Format gambar (JPG, PNG, WEBP). Maksimal {MAX_IMAGE_MB} MB."


class ProjectForm(ModelForm):
    class Meta:
        model = Projects
        fields = [
            "title",
            "description",
            "tech_stack",
            "project_url",
            "project_image",
            "project_date",
        ]

        labels = {
            "title": "Nama Proyek",
            "description": "Deskripsi Proyek",
            "tech_stack": "Tools yang Digunakan",
            "project_url": "URL Proyek",
            "project_image": "Gambar Proyek",
            "project_date": "Tanggal Pengerjaan",
        }

        help_texts = {
            "tech_stack": "Pisahkan dengan koma, misalnya: Django, Python, HTML, CSS",
            "project_image": IMAGE_HINT,
        }

        widgets = {
            "title": TextInput(attrs={"placeholder": "Portfolio Website", "maxlength": 255}),
            "description": Textarea(attrs={"placeholder": "Ceritakan Proyekmu", "rows": 3}),
            "tech_stack": TextInput(attrs={"placeholder": "Django, Python, HTML, CSS"}),
            "project_url": URLInput(attrs={"placeholder": "https://github.com/username/repo"}),
            "project_image": FileInput(attrs={"accept": "image/*"}),
            "project_date": DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def clean_title(self):
        title = strip_tags(self.cleaned_data["title"]).strip()
        if not title:
            raise ValidationError("Nama proyek tidak boleh hanya berisi tag HTML.")
        return title

    def clean_tech_stack(self):
        tech_stack = strip_tags(self.cleaned_data["tech_stack"]).strip()
        if not tech_stack:
            raise ValidationError("Tools tidak boleh kosong atau hanya berisi tag HTML.")
        return tech_stack

    def clean_description(self):
        description = strip_tags(self.cleaned_data["description"]).strip()
        if not description:
            raise ValidationError("Deskripsi tidak boleh kosong atau hanya berisi tag HTML.")
        return description


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """ImageField yang menerima banyak file sekaligus; hasil clean berupa list."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"accept": "image/*"}))
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        clean_one = super().clean
        if isinstance(data, (list, tuple)):
            return [clean_one(item, initial) for item in data]
        return [clean_one(data, initial)]


class ExperienceForm(ModelForm):
    images = MultipleImageField(
        required=False,
        label="Foto (boleh lebih dari satu)",
        help_text=IMAGE_HINT + " Foto akan tampil sebagai carousel.",
    )
    remove_images = forms.ModelMultipleChoiceField(
        queryset=ExperienceImage.objects.none(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Experience
        fields = ["title", "description", "category", "ended_at"]

        labels = {
            "title": "Judul Pengalaman",
            "description": "Deskripsi Pengalaman",
            "category": "Kategori",
            "ended_at": "Tanggal Selesai (kosongkan jika masih berlangsung)",
        }

        widgets = {
            "title": TextInput(attrs={"placeholder": "Asisten Dosen PBP", "maxlength": 255}),
            "description": Textarea(attrs={"placeholder": "Ceritakan apa yang kamu kerjakan", "rows": 3}),
            "ended_at": DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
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
            raise ValidationError("Judul pengalaman tidak boleh kosong atau hanya berisi tag HTML.")
        return title

    def clean_description(self):
        description = strip_tags(self.cleaned_data["description"]).strip()
        if not description:
            raise ValidationError("Deskripsi tidak boleh kosong atau hanya berisi tag HTML.")
        return description

    def clean_images(self):
        files = [f for f in self.cleaned_data.get("images", []) if f]
        for f in files:
            if f.size > MAX_IMAGE_MB * 1024 * 1024:
                raise ValidationError(f"{f.name}: ukuran gambar maksimal {MAX_IMAGE_MB} MB.")
        return files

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
            "name": "Nama Skill",
            "img_skill": "Logo Skill",
        }

        help_texts = {
            "img_skill": IMAGE_HINT,
        }

        widgets = {
            "name": TextInput(attrs={"placeholder": "Python"}),
            "img_skill": FileInput(attrs={"accept": "image/*"}),
        }


class SiteSettingForm(ModelForm):
    class Meta:
        model = SiteSetting
        fields = ["cv_url"]
        labels = {"cv_url": "Link CV"}
        widgets = {
            "cv_url": URLInput(attrs={"placeholder": "https://drive.google.com/file/d/..."}),
        }


class SuperuserLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise ValidationError("Akun ini tidak memiliki akses.", code="no_access")