from django.db import models
from django.utils import timezone
from django.conf import settings
from django.db.models import Max
import io

class FeeRecord(models.Model):
    STATUS_CHOICES = [('pending', 'Pending'), ('paid', 'Paid'), ('overdue', 'Overdue')]

    student      = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='fees')
    amount       = models.DecimalField(max_digits=10, decimal_places=2)
    due_date     = models.DateField()
    paid_date    = models.DateField(null=True, blank=True)
    status       = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    receipt_no   = models.CharField(max_length=20, unique=True, blank=True, null=True)
    description  = models.CharField(max_length=200, default='Monthly Hostel Fee')

    # --- THE MISSING METHOD ---
    def generate_new_receipt(self):
        """Generates a sequential receipt number: REC-2026-0001"""
        year = timezone.now().year
        prefix = f"REC-{year}-"
        
        last_receipt = FeeRecord.objects.filter(receipt_no__startswith=prefix).aggregate(Max('receipt_no'))['receipt_no__max']
        
        if not last_receipt:
            return f"{prefix}0001"
        
        try:
            last_num = int(last_receipt.split('-')[-1])
            new_num = last_num + 1
            return f"{prefix}{new_num:04d}"
        except (ValueError, IndexError):
            return f"{prefix}0001"

    def save(self, *args, **kwargs):
        # We only generate a receipt number if the status is 'paid' 
        # or if you want it generated immediately for pending ones.
        if not self.receipt_no and self.status == 'paid':
            self.receipt_no = self.generate_new_receipt() 
        super().save(*args, **kwargs)
        
    def mark_paid(self):
        self.status = 'paid'
        self.paid_date = timezone.now().date()
        # Using the generator instead of a random UUID for a cleaner look
        if not self.receipt_no:
            self.receipt_no = self.generate_new_receipt()
        self.save()

    def check_overdue(self):
        if self.status == 'pending' and self.due_date < timezone.now().date():
            self.status = 'overdue'
            self.save()

    def __str__(self):
        return f"{self.student.name} — ₹{self.amount} ({self.status})"

    class Meta:
        db_table = 'fee_records'
        ordering = ['-due_date']


# ── PDF Receipt Generation (Updated for StudentProfile) ─────────────────────

def generate_receipt_pdf(fee_record):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=60, bottomMargin=60)
    styles = getSampleStyleSheet()
    elements = []

    # Get Roll Number from the profile relation
    roll_no = "N/A"
    if hasattr(fee_record.student, 'student_data'):
        roll_no = fee_record.student.student_data.roll_number

    elements.append(Paragraph("<b>HOSTEL MANAGEMENT SYSTEM</b>", styles['Title']))
    elements.append(Paragraph("Payment Receipt", styles['Heading2']))
    elements.append(Spacer(1, 20))

    data = [
        ["Receipt No.", fee_record.receipt_no or "PENDING"],
        ["Student Name", fee_record.student.name],
        ["Roll Number", roll_no], # Fixed this line
        ["Description", fee_record.description],
        ["Amount Paid", f"Rs. {fee_record.amount}"],
        ["Payment Date", str(fee_record.paid_date) if fee_record.paid_date else "N/A"],
        ["Status", fee_record.status.upper()],
    ]
    
    t = Table(data, colWidths=[150, 300])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#2E5596')),
        ('TEXTCOLOR',  (0, 0), (0, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('PADDING', (0,0), (-1,-1), 12),
    ]))
    
    elements.append(t)
    elements.append(Spacer(1, 30))
    elements.append(Paragraph("This is a computer-generated receipt.", styles['Normal']))

    doc.build(elements)
    return buffer.getvalue()