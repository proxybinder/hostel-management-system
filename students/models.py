# students/models.py
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db.models import Max
from django.utils import timezone

class UserManager(BaseUserManager):
    def create_user(self, email, name, password=None, **extra):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        return self.create_user(email, name, password, **extra)

class User(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [('admin', 'Admin'), ('staff', 'Staff'), ('student', 'Student')]
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=150)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='student')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    def __str__(self):
        return f"{self.name} ({self.email})"

class StudentProfile(models.Model):
    
    COURSE_CHOICES = [
        ('B.Tech CSE', 'B.Tech Computer Science'),
        ('B.Tech IT', 'B.Tech Information Technology'),
        ('B.Tech ME', 'B.Tech Mechanical Engineering'),
        ('B.Tech ECE', 'B.Tech Electronics & Comm.'),
        ('BCA', 'Bachelor of Computer Applications'),
        ('MCA', 'Master of Computer Applications'),
    ]

    BLOCK_CHOICES = [
        ('A', 'Block A'),
        ('B', 'Block B'),
        ('C', 'Block C'),
        ('D', 'Block D'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_data')
    student_id = models.CharField(max_length=10, unique=True, blank=True, null=True)
    roll_number = models.CharField(max_length=30, blank=True, unique=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    
    # Updated to use choices
    course = models.CharField(max_length=100, choices=COURSE_CHOICES, blank=True)
    hostel_block = models.CharField(max_length=10, choices=BLOCK_CHOICES, blank=True, verbose_name="Block")
    
    room_number = models.CharField(max_length=10, blank=True, verbose_name="Room No")
    guardian_name = models.CharField(max_length=150, blank=True)
    guardian_phone = models.CharField(max_length=15, blank=True)
    admission_date = models.DateField(default=timezone.now)

    def save(self, *args, **kwargs):
        # 1. Generate ID
        if not self.student_id:
            last_id = StudentProfile.objects.aggregate(Max('student_id'))['student_id__max']
            self.student_id = str(int(last_id) + 1) if (last_id and last_id.isdigit()) else '1000000001'

        # 2. Generate Roll No
        if not self.roll_number:
            last_roll = StudentProfile.objects.aggregate(Max('roll_number'))['roll_number__max']
            if last_roll and last_roll.startswith('2HMS'):
                num_part = int(last_roll[4:])
                self.roll_number = f"2HMS{num_part + 1}"
            else:
                self.roll_number = '2HMS9001'

        # 3. Auto-Password Logic (Name@ID)
        if not self.pk:
            first_name = self.user.name.split()[0] if self.user.name else "Student"
            generated_password = f"{first_name}@{self.student_id}"
            self.user.set_password(generated_password)
            self.user.save()
            print(f"\n[AUTO-AUTH] Password for {self.user.email} is: {generated_password}\n")

        super().save(*args, **kwargs)

# Proxy Models for the Sidebar Panels
class AdminAccount(User):
    class Meta:
        proxy = True
        verbose_name = 'Staff/Admin'
        verbose_name_plural = 'Admin Panel'

class StudentAccount(User):
    class Meta:
        proxy = True
        verbose_name = 'Student'
        verbose_name_plural = 'Student Panel'