

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

ROLE_CHOICES = (('teacher','Teacher'), ('student','Student'))

class Subject(models.Model):
    """A subject in a class (e.g., Cyber Security) with planned lectures + schedule window."""
    name = models.CharField(max_length=200, unique=True)
    class_name = models.CharField(max_length=120, default="CSE-SEM-1")
    planned_lectures = models.PositiveIntegerField(default=24)
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.class_name} · {self.name}"

    @property
    def conducted_lectures(self):
        return self.sessions.count()

    @property
    def remaining_lectures(self):
        return max(self.planned_lectures - self.conducted_lectures, 0)

    @property
    def progress_percent(self):
        total_topics = Topic.objects.filter(chapter__subject=self).count()
        if total_topics == 0:
            return 0
        done = TopicStatus.objects.filter(topic__chapter__subject=self, completed=True).count()
        return round(done * 100 / total_topics, 1)

class Chapter(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='chapters')
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ('order', 'id')

    def __str__(self):
        return f"{self.subject.name}: {self.title}"

class Topic(models.Model):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name='topics')
    title = models.CharField(max_length=250)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ('order', 'id')
        unique_together = ('chapter','title')

    def __str__(self):
        return self.title

class TopicStatus(models.Model):
    """Completion status at class/subject level (teacher updates, students view)."""
    topic = models.OneToOneField(Topic, on_delete=models.CASCADE, related_name='status')
    completed = models.BooleanField(default=False)
    updated_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.topic} - {'Done' if self.completed else 'Pending'}"

class LectureSession(models.Model):
    """Attendance & lecture count tracking."""
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='sessions')
    date = models.DateField(default=timezone.now)
    attendees = models.PositiveIntegerField(default=0)
    notes = models.CharField(max_length=250, blank=True)

    class Meta:
        ordering = ('-date','-id')

    def __str__(self):
        return f"{self.subject.name} · {self.date} · {self.attendees}"

class Enrollment(models.Model):
    """Student enrollment to subjects."""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')

    class Meta:
        unique_together = ('user','subject','role')

    def __str__(self):
        return f"{self.user.username} → {self.subject.name} ({self.role})"
