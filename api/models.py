from django.db import models
from django.contrib.auth.hashers import make_password


# ---------- College ----------
class College(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255, unique=True)
    address = models.TextField(blank=True, null=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = "colleges"

    def __str__(self):
        return self.name


# ---------- Department ----------
class Department(models.Model):
    id = models.BigAutoField(primary_key=True)
    college = models.ForeignKey(College, on_delete=models.CASCADE, related_name="departments")
    name = models.CharField(max_length=255, unique=True)

    class Meta:
        db_table = "departments"

    def __str__(self):
        return f"{self.name} ({self.college.name})"


# ---------- Roles ----------
class Roles(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = "roles"

    def __str__(self):
        return self.name


# ---------- Users ----------
from django.db import models
from django.contrib.auth.hashers import make_password

class Users(models.Model):
    id = models.BigAutoField(primary_key=True)
    college = models.ForeignKey("College", on_delete=models.CASCADE, related_name="users")
    department = models.ForeignKey("Department", on_delete=models.SET_NULL, null=True, blank=True, related_name="users")
    role = models.ForeignKey(
    "Roles",
    on_delete=models.SET_NULL,   # if role deleted → set to NULL
    null=True,
    blank=True,
    related_name="users"
)

    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)  # stored as hash
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    status = models.BooleanField(default=True)
    fcm_token = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "users"

    def save(self, *args, **kwargs):
        # Hash password if not already hashed
        if self.password and not self.password.startswith("pbkdf2_"):
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.email})"


# ---------- Notification ----------
class Notification(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name="notifications")
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        db_table = "notifications"

    def __str__(self):
        return f"Notification for {self.user.name}"


# ---------- Class ----------
class Class(models.Model):
    id = models.BigAutoField(primary_key=True)
    college = models.ForeignKey(College, on_delete=models.CASCADE, related_name="classes")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="classes")
    name = models.CharField(max_length=255)

    class Meta:
        db_table = "classes"

    def __str__(self):
        return f"{self.name} - {self.department.name}"


# ---------- Subjects ----------
class Subjects(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True)
    college = models.ForeignKey(College, on_delete=models.CASCADE, related_name="subjects")
    dept = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="subjects")

    class Meta:
        db_table = "subjects"

    def __str__(self):
        return f"{self.name} ({self.code})"


# ---------- Student ----------
class Student(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(Users, on_delete=models.CASCADE, related_name="student_profile")
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name="students")
    roll_no = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "students"

    def __str__(self):
        return f"{self.user.name} ({self.roll_no})"


# ---------- Teacher Assignment ----------
class TeacherAssignment(models.Model):
    id = models.BigAutoField(primary_key=True)
    teacher = models.ForeignKey(Users, on_delete=models.CASCADE, related_name="teacher_assignments")
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name="teacher_assignments")
    subject = models.ForeignKey(Subjects, on_delete=models.CASCADE, related_name="teacher_assignments")

    class Meta:
        db_table = "teacher_assignments"
        unique_together = ("teacher", "class_obj", "subject")

    def __str__(self):
        return f"{self.teacher.name} -> {self.subject.name} ({self.class_obj.name})"


# ---------- Session ----------
class Session(models.Model):
    id = models.BigAutoField(primary_key=True)
    class_obj = models.ForeignKey(Class, on_delete=models.CASCADE, related_name="sessions")
    subject = models.ForeignKey(Subjects, on_delete=models.CASCADE, related_name="sessions")
    teacher = models.ForeignKey(Users, on_delete=models.CASCADE, related_name="sessions")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()

    class Meta:
        db_table = "sessions"

    def __str__(self):
        return f"Session {self.subject.name} ({self.class_obj.name})"


# ---------- Attendance ----------
class Attendance(models.Model):
    id = models.BigAutoField(primary_key=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name="attendance")
    session = models.ForeignKey(Session, on_delete=models.CASCADE, related_name="attendance")
    college = models.ForeignKey(College, on_delete=models.CASCADE, related_name="attendance")
    status = models.BooleanField(default=True)  # True = Present, False = Absent
    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "attendance"
        unique_together = ("student", "session")

    def __str__(self):
        return f"{self.student.user.name} - {self.session.subject.name}"


# ---------- Virtual Room ----------
class VirtualRoom(models.Model):
    id = models.BigAutoField(primary_key=True)
    college = models.ForeignKey(
        "College",
        on_delete=models.CASCADE,
        related_name="virtualrooms",
        db_column="college_id",
        null=True,  # because your table allows null
        blank=True
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    center_lat = models.FloatField()
    center_long = models.FloatField()
    radius = models.FloatField()
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()

    class Meta:
        db_table = "virtualrooms"

    def __str__(self):
        return f"{self.name} ({self.college.name if self.college else 'No College'})"
