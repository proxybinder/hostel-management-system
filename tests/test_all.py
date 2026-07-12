"""
Test Cases — Hostel Room Allocation & Complaint Management System
Run with:  pytest --ds=hostel_mgmt.settings -v

Requires: pytest, pytest-django, model_bakery
"""
import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.utils import timezone
from datetime import date, timedelta


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    from students.models import Student
    return Student.objects.create_superuser(
        email='admin@hostel.com', password='Admin@1234', name='Admin User'
    )


@pytest.fixture
def student_user(db):
    from students.models import Student
    return Student.objects.create_user(
        email='student@hostel.com', password='Student@1234',
        name='Ravi Kumar', roll_number='CS2024001', course='B.Tech CSE'
    )


@pytest.fixture
def auth_client_student(api_client, student_user):
    api_client.force_authenticate(user=student_user)
    return api_client


@pytest.fixture
def auth_client_admin(api_client, admin_user):
    api_client.force_authenticate(user=admin_user)
    return api_client


@pytest.fixture
def sample_room(db):
    from rooms.models import Room
    return Room.objects.create(
        room_number='101', room_type='single', capacity=1, floor=1, monthly_fee=5000
    )


@pytest.fixture
def double_room(db):
    from rooms.models import Room
    return Room.objects.create(
        room_number='201', room_type='double', capacity=2, floor=2, monthly_fee=3500
    )


# ─── MODULE 1: Student Registration & Login ──────────────────────────────────

class TestStudentRegistration:

    @pytest.mark.django_db
    def test_TC01_register_valid_student(self, api_client):
        """TC-01: Valid registration creates a new student account."""
        data = {'email': 'new@hostel.com', 'name': 'Priya Sharma',
                'phone': '9876543210', 'password': 'Secure@123'}
        resp = api_client.post('/api/students/register/', data)
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data['email'] == 'new@hostel.com'
        assert 'password' not in resp.data  # Password must not be returned

    @pytest.mark.django_db
    def test_TC02_register_duplicate_email_rejected(self, api_client, student_user):
        """TC-02: Duplicate email registration returns 400."""
        data = {'email': 'student@hostel.com', 'name': 'Another', 'password': 'Pass@1234'}
        resp = api_client.post('/api/students/register/', data)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db
    def test_TC03_register_weak_password_rejected(self, api_client):
        """TC-03: Password shorter than 8 chars is rejected."""
        data = {'email': 'weak@hostel.com', 'name': 'Test', 'password': '123'}
        resp = api_client.post('/api/students/register/', data)
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db
    def test_TC04_login_valid_credentials_returns_token(self, api_client, student_user):
        """TC-04: Valid login returns access and refresh JWT tokens."""
        resp = api_client.post('/api/auth/token/', {
            'email': 'student@hostel.com', 'password': 'Student@1234'
        })
        assert resp.status_code == status.HTTP_200_OK
        assert 'access' in resp.data
        assert 'refresh' in resp.data

    @pytest.mark.django_db
    def test_TC05_login_wrong_password_rejected(self, api_client, student_user):
        """TC-05: Wrong password returns 401."""
        resp = api_client.post('/api/auth/token/', {
            'email': 'student@hostel.com', 'password': 'WrongPass'
        })
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.django_db
    def test_TC06_profile_requires_authentication(self, api_client):
        """TC-06: Unauthenticated request to profile returns 401."""
        resp = api_client.get('/api/students/profile/')
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.django_db
    def test_TC07_student_cannot_access_admin_list(self, auth_client_student):
        """TC-07: Student role cannot access admin student list endpoint."""
        resp = auth_client_student.get('/api/students/')
        assert resp.status_code == status.HTTP_403_FORBIDDEN


# ─── MODULE 2: Room Allocation ───────────────────────────────────────────────

class TestRoomAllocation:

    @pytest.mark.django_db
    def test_TC08_available_rooms_list(self, auth_client_student, sample_room, double_room):
        resp = auth_client_student.get('/api/rooms/')
        assert resp.status_code == status.HTTP_200_OK
        rooms = resp.data if isinstance(resp.data, list) else resp.data.get('results', resp.data)
        assert any(r['room_number'] == '101' for r in rooms)

    @pytest.mark.django_db
    def test_TC09_admin_can_allocate_room(self, auth_client_admin, student_user, sample_room):
        """TC-09: Admin can allocate an available room to a student."""
        resp = auth_client_admin.post('/api/rooms/allocations/', {
            'student': student_user.id, 'room': sample_room.id
        })
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data['status'] == 'active'

    @pytest.mark.django_db
    def test_TC10_full_room_cannot_be_allocated(self, auth_client_admin, student_user, sample_room, db):
        from rooms.models import Allocation
        Allocation.objects.create(student=student_user, room=sample_room)
        sample_room.status = 'full'
        sample_room.save()
        from students.models import Student
        second = Student.objects.create_user(email='s2@test.com', password='Test@1234', name='S2')
        resp = auth_client_admin.post('/api/rooms/allocations/', {
            'student': second.id, 'room': sample_room.id
        })
        assert resp.status_code in [status.HTTP_400_BAD_REQUEST, status.HTTP_500_INTERNAL_SERVER_ERROR]

    @pytest.mark.django_db
    def test_TC11_student_cannot_self_allocate(self, auth_client_student, sample_room, student_user):
        """TC-11: Student role cannot create allocations."""
        resp = auth_client_student.post('/api/rooms/allocations/', {
            'student': student_user.id, 'room': sample_room.id
        })
        assert resp.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db
    def test_TC12_room_status_updates_on_allocation(self, auth_client_admin, student_user, sample_room):
        """TC-12: Room status becomes 'full' after all beds are allocated."""
        from rooms.models import Room
        auth_client_admin.post('/api/rooms/allocations/', {
            'student': student_user.id, 'room': sample_room.id
        })
        sample_room.refresh_from_db()
        assert sample_room.status == 'full'


# ─── MODULE 3: Fee Management ────────────────────────────────────────────────

class TestFeeManagement:

    @pytest.fixture
    def pending_fee(self, db, student_user):
        from fees.models import FeeRecord
        return FeeRecord.objects.create(
            student=student_user, amount=5000,
            due_date=date.today() + timedelta(days=10),
            description='Monthly Hostel Fee - April 2026'
        )

    @pytest.mark.django_db
    def test_TC13_student_views_own_fees(self, auth_client_student, pending_fee):
        resp = auth_client_student.get('/api/fees/')
        assert resp.status_code == status.HTTP_200_OK
        fees = resp.data if isinstance(resp.data, list) else resp.data.get('results', resp.data)
        assert len(fees) >= 1

    @pytest.mark.django_db
    def test_TC14_mock_payment_marks_fee_paid(self, auth_client_student, pending_fee):
        """TC-14: Submitting mock payment sets status to 'paid' and assigns receipt_no."""
        resp = auth_client_student.post(f'/api/fees/{pending_fee.id}/pay/')
        assert resp.status_code == status.HTTP_200_OK
        pending_fee.refresh_from_db()
        assert pending_fee.status == 'paid'
        assert pending_fee.receipt_no.startswith('RCPT-')

    @pytest.mark.django_db
    def test_TC15_already_paid_fee_cannot_be_paid_again(self, auth_client_student, pending_fee):
        """TC-15: Paying an already-paid fee returns 400."""
        pending_fee.mark_paid()
        resp = auth_client_student.post(f'/api/fees/{pending_fee.id}/pay/')
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db
    def test_TC16_receipt_pdf_returned_for_paid_fee(self, auth_client_student, pending_fee):
        """TC-16: Receipt download endpoint returns PDF content-type."""
        pending_fee.mark_paid()
        resp = auth_client_student.get(f'/api/fees/{pending_fee.id}/receipt/')
        assert resp.status_code == status.HTTP_200_OK
        assert resp['Content-Type'] == 'application/pdf'


# ─── MODULE 4: Complaint Tracking ───────────────────────────────────────────

class TestComplaintTracking:

    @pytest.fixture
    def complaint(self, db, student_user, sample_room):
        from complaints.models import Complaint
        return Complaint.objects.create(
            student=student_user, room=sample_room,
            category='electrical', priority='high',
            description='Power socket not working in room 101'
        )

    @pytest.mark.django_db
    def test_TC17_student_submits_complaint(self, auth_client_student):
        """TC-17: Student can submit a new complaint successfully."""
        resp = auth_client_student.post('/api/complaints/', {
            'category': 'plumbing', 'priority': 'medium',
            'description': 'Tap leaking in bathroom'
        })
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data['status'] == 'submitted'

    @pytest.mark.django_db
    def test_TC18_student_cannot_see_other_complaints(self, auth_client_student, complaint, db):
        from students.models import Student
        from complaints.models import Complaint
        other = Student.objects.create_user(email='other@test.com', password='Test@1234', name='Other')
        Complaint.objects.create(student=other, category='electrical', description='Other issue', priority='low')
        resp = auth_client_student.get('/api/complaints/')
        complaints = resp.data if isinstance(resp.data, list) else resp.data.get('results', resp.data)
        student_ids = [c['student'] for c in complaints]
        assert all(sid == auth_client_student.handler._force_user.id for sid in student_ids)

    @pytest.mark.django_db
    def test_TC19_admin_updates_complaint_status(self, auth_client_admin, complaint):
        """TC-19: Admin can update complaint status to 'in_progress'."""
        resp = auth_client_admin.patch(f'/api/complaints/{complaint.id}/status/', {
            'status': 'in_progress'
        })
        assert resp.status_code == status.HTTP_200_OK
        complaint.refresh_from_db()
        assert complaint.status == 'in_progress'

    @pytest.mark.django_db
    def test_TC20_resolved_complaint_gets_timestamp(self, auth_client_admin, complaint):
        """TC-20: Resolving a complaint sets resolved_at timestamp."""
        auth_client_admin.patch(f'/api/complaints/{complaint.id}/status/', {
            'status': 'resolved', 'resolution_note': 'Socket replaced.'
        })
        complaint.refresh_from_db()
        assert complaint.resolved_at is not None
        assert complaint.status == 'resolved'


# ─── MODULE 5: Admin Dashboard ───────────────────────────────────────────────

class TestAdminDashboard:

    @pytest.mark.django_db
    def test_TC21_admin_stats_endpoint_returns_counts(self, auth_client_admin, student_user, sample_room):
        """TC-21: Admin stats endpoint returns occupancy, fee, and complaint counts."""
        resp = auth_client_admin.get('/api/students/admin/stats/')
        assert resp.status_code == status.HTTP_200_OK
        assert 'total_students' in resp.data
        assert 'available_rooms' in resp.data
        assert 'open_complaints' in resp.data

    @pytest.mark.django_db
    def test_TC22_student_cannot_access_stats(self, auth_client_student):
        """TC-22: Student role is denied access to admin stats."""
        resp = auth_client_student.get('/api/students/admin/stats/')
        assert resp.status_code == status.HTTP_403_FORBIDDEN
