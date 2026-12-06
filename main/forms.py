from django.contrib.auth.forms import AuthenticationForm                                        
from django.forms import ModelForm, TextInput, Textarea, URLInput, DateInput, DateTimeInput     
from main.models import Projects, Experience, Skill, SiteSetting                                
from django.core.exceptions import ValidationError                                              
from django.utils.html import strip_tags     

class ProjectForm(ModelForm):
    class Meta:
        model = Projects
        fields = [
            "title",
            "description",
            "tech_stack",
            "project_url",
            "project_image_url",
            "project_date",
        ]

        labels = {
            "title": "Nama Proyek",
            "description": "Deskripsi Proyek",
            "tech_stack": "Teknologi yang Digunakan",
            "project_url": "URL Proyek",
            "project_image_url": "URL Gambar Proyek",
            "project_date": "Tanggal Pengerjaan",
        }

        widgets = {
            "title": TextInput(
                attrs={
                    "placeholder": "Portfolio Website",
                    "maxlength": 255,
                }
            ),
            "description": Textarea(
                attrs={
                    "placeholder": "Ceritakan Proyekmu",
                    "rows": 3,
                }
            ),
            "tech_stack": TextInput(
                attrs={
                    "placeholder": "Django, Python, HTML, CSS",
                }
            ),
            "project_url": URLInput(
                attrs={
                    "placeholder": "https://github.com/kakBurhan/burhanquestv4",
                }
            ),
            "project_image_url": URLInput(
                attrs={
                    "placeholder": "https://drive.google.com/thumbnail?id=...&sz=w1000",
                }
            ),
            "project_date": DateInput(
                attrs={
                    "type": "date"
                },
                format="%Y-%m-%d",
            ),
        }
    def clean_title(self):
        title = strip_tags(self.cleaned_data["title"]).strip()
        if not title:
            raise ValidationError("Nama proyek tidak boleh hanya berisi tag HTML.")
        return title

    def clean_tech_stack(self):
        tech_stack = strip_tags(self.cleaned_data["tech_stack"]).strip()
        if not tech_stack:
            raise ValidationError("Teknologi tidak boleh kosong atau hanya berisi tag HTML.")
        return tech_stack

    def clean_description(self):
        description = strip_tags(self.cleaned_data["description"]).strip()
        if not description:
            raise ValidationError("Deskripsi tidak boleh kosong atau hanya berisi tag HTML.")
        return description
    
class ExperienceForm(ModelForm):
    class Meta:
        model = Experience
        fields = [
            "title",
            "description",
            "category",
            "thumbnail",
            "ended_at",
        ]

        labels = {
            "title": "Judul Pengalaman",
            "description": "Deskripsi Pengalaman",
            "category": "Kategori",
            "thumbnail": "URL Gambar",
            "ended_at": "Tanggal Selesai (kosongkan jika masih berlangsung)",
        }

        widgets = {
            "title": TextInput(
                attrs={
                    "placeholder": "Asisten Dosen PBP",
                    "maxlength": 255,
                }
            ),
            "description": Textarea(
                attrs={
                    "placeholder": "Ceritakan apa yang kamu kerjakan",
                    "rows": 3,
                }
            ),
            "thumbnail": URLInput(
                attrs={
                    "placeholder": "https://drive.google.com/thumbnail?id=...&sz=w1000",
                }
            ),
            "ended_at": DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
        }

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


class SkillForm(ModelForm):
    class Meta:
        model = Skill
        fields = [
            "name", "img_skill", 
        ]

        labels = {
            "name": "Nama Skill",
            "img_skill": "URL logo skill"
        }

        widgets = {
            "name": TextInput(
                attrs= {
                    "placeholder": "Python",
                }
            ),

            "img_skill": URLInput(
                attrs= {
                    "placeholder": "https://drive.google.com/thumbnail?id=...&sz=w1000",
                }
            ),
        }


class SuperuserLoginForm(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser:
            raise ValidationError("Akun ini tidak memiliki akses.", code="no_access")

class SiteSettingForm(ModelForm):
    class Meta:
        model = SiteSetting
        fields = ["cv_url"]
        labels = {"cv_url": "Link CV"}
        widgets = {
            "cv_url": URLInput(attrs={"placeholder": "https://drive.google.com/file/d/..."}),
        }