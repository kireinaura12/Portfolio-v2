import uuid
from datetime import date

from django.core.exceptions import ValidationError
from django.db import models

MAX_IMAGE_MB = 5


def validate_image_size(file):
    if file.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f"Maximum image size is {MAX_IMAGE_MB} MB.")


class Experience(models.Model):
    EXPERIENCE_CHOICES = [
        ('internship', 'Internship'),
        ('research', 'Research'),
        ('volunteer', 'Volunteer'),
        ('part-time', 'Part-Time'),
        ('full-time', 'Full-Time'),
        ('freelance', 'Freelance'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='full-time')
    started_at = models.DateField(default=date.today)
    ended_at = models.DateField(blank=True, null=True)

    def __str__(self):
        return self.title

    @property
    def is_ongoing(self):
        return self.ended_at is None


class ExperienceImage(models.Model):
    """An experience entry can have multiple photos displayed as a carousel."""
    experience = models.ForeignKey(Experience, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="experience/", validators=[validate_image_size])

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.experience.title} ({self.pk})"


class Skill(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50)
    created_at = models.DateField(default=date.today)
    img_skill = models.ImageField(upload_to="skills/", blank=True, validators=[validate_image_size])

    class Meta:
        ordering = ["created_at", "name"]

    def __str__(self):
        return self.name


class Projects(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField()
    skills = models.ManyToManyField(Skill, blank=True, related_name="projects")
    tech_stack = models.CharField(max_length=255, blank=True)  # legacy fallback / synced from skills
    project_url = models.URLField(blank=True)
    project_image = models.ImageField(upload_to="projects/", blank=True, validators=[validate_image_size])
    project_date = models.DateField(default=date.today)

    def __str__(self):
        return self.title

    @property
    def tools_list(self):
        """Returns linked Skill names plus any legacy tech_stack values (deduplicated)."""
        tools = []
        seen = set()

        for skill in self.skills.all():
            key = skill.name.strip().lower()
            if key and key not in seen:
                seen.add(key)
                tools.append(skill.name.strip())

        if self.tech_stack:
            for item in self.tech_stack.split(","):
                name = item.strip()
                key = name.lower()
                if name and key not in seen:
                    seen.add(key)
                    tools.append(name)

        return tools


class Education(models.Model):
    """Managed via Django admin (ADMIN_PATH). Leave end_year empty if ongoing."""
    institution = models.CharField(max_length=255)
    major = models.CharField(max_length=255, blank=True)
    start_year = models.PositiveSmallIntegerField()
    end_year = models.PositiveSmallIntegerField(blank=True, null=True)

    class Meta:
        ordering = ["start_year"]
        verbose_name_plural = "education"

    def __str__(self):
        return self.institution

    @property
    def year_range(self):
        return f"{self.start_year} – {self.end_year or 'present'}"


class EducationImage(models.Model):
    education = models.ForeignKey(Education, related_name="images", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="education/", validators=[validate_image_size])

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.education.institution} ({self.pk})"


class SiteSetting(models.Model):
    """Singleton row (pk=1) storing the CV link editable in admin mode."""
    cv_url = models.URLField(blank=True, max_length=500)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return "Site settings"
