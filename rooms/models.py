from django.db import models
from django.conf import settings


class Room(models.Model):
    TYPE_CHOICES = [('single', 'Single'), ('double', 'Double'), ('dormitory', 'Dormitory')]
    STATUS_CHOICES = [('available', 'Available'), ('full', 'Full'), ('maintenance', 'Under Maintenance')]

    room_number = models.CharField(max_length=10, unique=True)
    room_type   = models.CharField(max_length=15, choices=TYPE_CHOICES)
    capacity    = models.PositiveIntegerField(default=1)
    floor       = models.PositiveIntegerField(default=1)
    monthly_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    status      = models.CharField(max_length=15, choices=STATUS_CHOICES, default='available')
    amenities   = models.TextField(blank=True, help_text="Comma-separated list")

    def occupied_count(self):
        return self.allocations.filter(status='active').count()

    def update_status(self):
        if self.occupied_count() >= self.capacity:
            self.status = 'full'
        else:
            self.status = 'available'
        self.save()

    def __str__(self):
        return f"Room {self.room_number} ({self.room_type})"

    class Meta:
        db_table = 'rooms'
        ordering = ['floor', 'room_number']


class Allocation(models.Model):
    STATUS_CHOICES = [('active', 'Active'), ('vacated', 'Vacated'), ('transferred', 'Transferred')]

    # 1. CHANGE THIS: Point to StudentProfile instead of User
    student = models.ForeignKey(
        'students.StudentProfile', 
        on_delete=models.CASCADE, 
        related_name='allocations' 
    )
    room = models.ForeignKey('rooms.Room', on_delete=models.CASCADE, related_name='allocations')
    alloc_date = models.DateField(auto_now_add=True)
    vacate_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='active')
    notes = models.TextField(blank=True)

    class Meta:
        db_table = 'allocations'
        # This ensures a student can only have one active record for a specific room
        unique_together = [('student', 'room', 'status')]

    def __str__(self):
        # 2. CHANGE THIS: Access name through the 'user' relation
        return f"{self.student.user.name} → Room {self.room.room_number}"

    def save(self, *args, **kwargs):
        if self._state.adding and self.room.status == 'full':
            raise ValueError("Room is already at full capacity.")
        super().save(*args, **kwargs)
        self.room.update_status()
