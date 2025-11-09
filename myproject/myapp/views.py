from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, HttpResponseBadRequest
from django.utils import timezone
from django.db.models import Count
from .models import Subject, Chapter, Topic, TopicStatus, LectureSession, Enrollment

def _is_teacher(user):
    return user.is_staff or user.groups.filter(name__iexact='Teacher').exists()

def _is_student(user):
    return user.groups.filter(name__iexact='Student').exists()

@login_required
def home(request):
    return redirect('teacher_dashboard' if _is_teacher(request.user) else 'student_dashboard')

@login_required
def teacher_dashboard(request):
    subjects = Subject.objects.all().order_by('class_name','name')  # simple: all subjects
    alerts = []
    today = timezone.now().date()
    for s in subjects:
        # simple weeks-left heuristic
        weeks_left = max(((s.end_date - today).days // 7) if s.end_date else 12, 1)
        left_pct = 100 - s.progress_percent
        if left_pct > weeks_left * 5:  # arbitrary nudge: >5% per remaining week
            alerts.append(f"{s.name}: {left_pct:.0f}% syllabus left but only ~{weeks_left} weeks remain.")
    return render(request, 'myapp/teacher_dashboard.html', {'subjects': subjects, 'alerts': alerts})

@login_required
def student_dashboard(request):
    subs = Subject.objects.all().order_by('name')
    # If you wire enrollments, filter: subs = Subject.objects.filter(enrollment__user=request.user, enrollment__role='student')
    return render(request, 'myapp/student_dashboard.html', {'subjects': subs})

@login_required
def subject_detail(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    chapters = (Chapter.objects.filter(subject=subject)
                .prefetch_related('topics__status'))
    sessions = subject.sessions.all()[:10]
    return render(request, 'myapp/subject_detail.html', {
        'subject': subject, 'chapters': chapters, 'sessions': sessions, 'is_teacher': _is_teacher(request.user)
    })

@login_required
def progress_partial(request, pk):
    """HTMX-polled progress bar."""
    subject = get_object_or_404(Subject, pk=pk)
    return render(request, 'myapp/_progress_bar.html', {'subject': subject})

@login_required
def toggle_topic(request, topic_id):
    if request.method != 'POST':
        return HttpResponseBadRequest("POST only")
    topic = get_object_or_404(Topic, pk=topic_id)
    st, _ = TopicStatus.objects.get_or_create(topic=topic)
    st.completed = not st.completed
    st.updated_by = request.user
    st.save()
    # return the updated row + allow outer page to poll progress bar separately
    return render(request, 'myapp/_topic_row.html', {'t': topic, 'is_teacher': _is_teacher(request.user)})

@login_required
def add_session(request, pk):
    """Add a lecture session (attendance + notes)."""
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        attendees = int(request.POST.get('attendees') or 0)
        notes = request.POST.get('notes','')
        LectureSession.objects.create(subject=subject, attendees=attendees, notes=notes)
        return redirect('subject_detail', pk=pk)
    return HttpResponseBadRequest("POST only")

@login_required
def subject_report(request, pk):
    """Printable HTML that users can save as PDF via browser."""
    subject = get_object_or_404(Subject, pk=pk)
    chapters = Chapter.objects.filter(subject=subject).prefetch_related('topics__status')
    return render(request, 'myapp/report_subject.html', {'subject': subject, 'chapters': chapters})
