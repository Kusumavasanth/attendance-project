from django.urls import path
from . import views

urlpatterns = [

    # Root URL -> Student Login
    path('', views.index, name='index'),

    # Teacher Login
    path('teacher-login/', views.teacher_login, name='teacher_login'),
    path('teacher-logout/', views.teacher_logout, name='teacher_logout'),

    # Teacher Dashboard
    path('dashboard/', views.home, name='home'),

    # Student CRUD
    path('import-students/', views.import_students, name='import_students'),
    path('add-student/', views.add_student, name='add_student'),
    path('students/', views.student_list, name='student_list'),
    path('edit-student/<int:id>/', views.edit_student, name='edit_student'),
    path('delete-student/<int:id>/', views.delete_student, name='delete_student'),

    # Subject CRUD
    path('add-subject/', views.add_subject, name='add_subject'),
    path('subjects/', views.subject_list, name='subject_list'),
    path('edit-subject/<int:id>/', views.edit_subject, name='edit_subject'),
    path('delete-subject/<int:id>/', views.delete_subject, name='delete_subject'),

    # Attendance Report
    path('attendance-report/', views.attendance_report, name='attendance_report'),

    # Student Login
    path('student-login/', views.student_login, name='student_login'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),
    path('student-logout/', views.student_logout, name='student_logout'),
]