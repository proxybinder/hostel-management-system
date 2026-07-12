from django.db import models
from django.conf import settings

class VisitorLog(models.Model):
    PURPOSE_CHOICES = [
        ('family',   'Family Visit'),
        ('friend',   'Friend Visit'),
        ('official', 'Official Purpose'),
        ('delivery', 'Delivery'),
        ('other',    'Other'),
    ]
    STATUS_CHOICES = [
        ('pending',  'Pending Approval'),
        ('approved', 'Approved / Checked In'),
        ('rejected', 'Rejected'),
        ('checked_out', 'Checked Out'),
    ]

    student      = models.ForeignKey('students.StudentProfile', on_delete=models.CASCADE, related_name='visitors')
    visitor_name = models.CharField(max_length=150)
    visitor_phone= models.CharField(max_length=15, blank=True)
    id_proof     = models.CharField(max_length=50, blank=True)
    purpose      = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='other')
    status       = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    check_in     = models.DateTimeField(null=True, blank=True)
    check_out    = models.DateTimeField(null=True, blank=True)
    notes        = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.visitor_name} → {self.student.user.name} ({self.status})"

    class Meta:
        db_table = 'visitor_logs'
        ordering = ['-created_at']