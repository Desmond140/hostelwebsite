from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin


class StudentManager(BaseUserManager):
    def create_user(self, email, admission_number, password=None, **extra_fields):
        if not email: raise ValueError("Users must have an email address")
        email = self.normalize_email(email)
        user = self.model(email=email, admission_number=admission_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, admission_number, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, admission_number, password, **extra_fields)


class Student(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    admission_number = models.CharField(max_length=30, unique=True)
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    phone = models.CharField(max_length=20, blank=True)
    course = models.CharField(max_length=100, null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('M', 'Male'), ('F', 'Female')], null=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = StudentManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['admission_number']
    profile_picture = models.ImageField(upload_to='profiles/', default='profiles/default.png', null=True, blank=True)


class Room(models.Model):
    room_number = models.CharField(max_length=10)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return self.room_number


class Booking(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default='pending')  # pending, approved, rejected
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)
    transaction_id = models.CharField(max_length=100, blank=True,  null=True)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    duration_months = models.PositiveIntegerField(default=1)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

class ContactInquiry(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inquiry from {self.full_name} - {self.subject}"

class Amenity(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    image = models.ImageField(upload_to='amenities/')
    icon_class = models.CharField(max_length=50, help_text="e.g., fas fa-dumbbell")

    def __str__(self):
        return self.name

