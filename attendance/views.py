import pandas as pd
from django.shortcuts import render, redirect

def index(request):
    return render(request, 'index.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Student, Subject, Attendance


# ---------------- TEACHER LOGIN
def teacher_login(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        if username == "admin" and password == "admin123":

            request.session['user_role'] = 'teacher'
            request.session['user_id'] = None

            return redirect('/dashboard/')

        messages.error(request, "Invalid Username or Password")

    return render(request, 'teacher_login.html')

# ---------------- TEACHER LOGOUT
def teacher_logout(request):

    request.session.flush()
    return redirect('/teacher-login/')


# ---------------- HOME
def home(request):

    # ✅ Teacher only access
    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')

    if request.method == "POST":

        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")
        attendance_date = request.POST.get("date")
        status = request.POST.get("status")

        already_exists = Attendance.objects.filter(
            student_id=student_id,
            subject_id=subject_id,
            date=attendance_date
        ).exists()

        if already_exists:
            messages.error(request, "Attendance already submitted for this date.")

        else:
            Attendance.objects.create(
                student_id=student_id,
                subject_id=subject_id,
                date=attendance_date,
                status=status
            )

            messages.success(request, "Attendance saved successfully.")

        return redirect('/')

    students = Student.objects.all()
    subjects = Subject.objects.all()
    attendance = Attendance.objects.all().order_by('-date')

    return render(request, 'home.html', {
        'students': students,
        'subjects': subjects,
        'attendance': attendance
    })

# ---------------- ADD STUDENT
def add_student(request):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')

    if request.method == "POST":

        name = request.POST.get("name")
        usn = request.POST.get("usn")
        password = request.POST.get("password")

        Student.objects.create(
            name=name,
            usn=usn,
            password=password
        )

        return redirect('/students/')

    return render(request, 'add_student.html')


# ---------------- STUDENT LIST
def import_students(request):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')

    if request.method == 'POST':

        excel_file = request.FILES['file']

        df = pd.read_excel(excel_file)

        for index, row in df.iterrows():

            Student.objects.get_or_create(
                usn=row['USN'],
                defaults={
                    'name': row['Name'],
                    'password': row['Password']
                }
            )

        messages.success(
            request,
            "Students imported successfully"
        )

        return redirect('/students/')

    return render(request, 'import_students.html')


# ---------------- STUDENT LIST
def student_list(request):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')

    students = Student.objects.all()

    return render(
        request,
        'student_list.html',
        {'students': students}
    )



# ---------------- EDIT STUDENT
def edit_student(request, id):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')
    student = Student.objects.get(id=id)

    if request.method == "POST":

        student.name = request.POST.get("name")
        student.usn = request.POST.get("usn")
        student.password = request.POST.get("password")

        student.save()

        return redirect('student_list')

    return render(request, 'edit_student.html', {
        'student': student
    })


# ---------------- DELETE STUDENT
def delete_student(request, id):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')
    student = Student.objects.get(id=id)
    student.delete()

    return redirect('student_list')


# ---------------- ADD SUBJECT
def add_subject(request):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')
    if request.method == "POST":

        name = request.POST.get("name")

        Subject.objects.create(name=name)

        return redirect('/subjects/')

    return render(request, 'add_subject.html')


# ---------------- SUBJECT LIST
def subject_list(request):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')

    subjects = Subject.objects.all()

    return render(request, 'subject_list.html', {
        'subjects': subjects
    })


# ---------------- EDIT SUBJECT
def edit_subject(request, id):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')
    subject = Subject.objects.get(id=id)

    if request.method == "POST":

        subject.name = request.POST.get("name")
        subject.save()

        return redirect('subject_list')

    return render(request, 'edit_subject.html', {
        'subject': subject
    })


# ---------------- DELETE SUBJECT
def delete_subject(request, id):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')
    subject = Subject.objects.get(id=id)
    subject.delete()

    return redirect('subject_list')


# ---------------- ATTENDANCE REPORT
def attendance_report(request):

    if request.session.get('user_role') != 'teacher':
        return redirect('/teacher-login/')

    students = Student.objects.all()

    report = []

    for student in students:

        total = Attendance.objects.filter(student=student).count()

        present = Attendance.objects.filter(
            student=student,
            status='Present'
        ).count()

        percentage = 0

        if total > 0:
            percentage = round((present / total) * 100, 2)

        report.append({
            'name': student.name,
            'usn': student.usn,
            'total': total,
            'present': present,
            'percentage': percentage
        })

    return render(
        request,
        'attendance_report.html',
        {'report': report}
    )


# ---------------- STUDENT LOGIN
def student_login(request):

    if request.method == "POST":

        usn = request.POST.get("usn")
        password = request.POST.get("password")

        try:

            student = Student.objects.get(
                usn=usn,
                password=password
            )

            request.session['user_role'] = 'student'
            request.session['user_role'] = 'student'
            request.session['user_id'] = student.id

            return redirect('/student-dashboard/')

        except Student.DoesNotExist:

            messages.error(
                request,
                "Invalid USN or Password"
            )

    return render(request, 'student_login.html')


# ---------------- STUDENT DASHBOARD
def student_dashboard(request):

    if request.session.get('user_role') != 'student':
        return redirect('/student-login/')

    student_id = request.session.get('user_id')
    student = Student.objects.get(id=student_id)

    attendance = Attendance.objects.filter(student=student)

    total = attendance.count()
    present = attendance.filter(status='Present').count()

    percentage = round((present / total) * 100, 2) if total > 0 else 0

    return render(request, 'student_dashboard.html', {
        'student': student,
        'attendance': attendance,
        'percentage': percentage
    })

# ---------------- STUDENT LOGOUT
def student_logout(request):

    request.session.flush()

    return redirect('/student-login/')