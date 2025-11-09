from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # dashboards
    path('teacher/', views.teacher_dashboard, name='teacher_dashboard'),
    path('student/', views.student_dashboard, name='student_dashboard'),

    # subject detail + partials
    path('subject/<int:pk>/', views.subject_detail, name='subject_detail'),
    path('subject/<int:pk>/progress/', views.progress_partial, name='progress_partial'),  # HTMX poll

    # topic toggle (HTMX)
    path('topic/<int:topic_id>/toggle/', views.toggle_topic, name='toggle_topic'),

    # attendance
    path('subject/<int:pk>/session/add/', views.add_session, name='add_session'),

    # printable reports
    path('report/subject/<int:pk>/', views.subject_report, name='subject_report'),
]
