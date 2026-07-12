# Test Cases — Hostel Room Allocation & Complaint Management System

| TC#   | Module              | Test Case Name                              | Input                                      | Expected Output                          | Priority |
|-------|---------------------|---------------------------------------------|--------------------------------------------|------------------------------------------|----------|
| TC-01 | Student Auth        | Valid registration                          | Valid email, name, phone, password (8+)    | 201 Created, student object returned      | High     |
| TC-02 | Student Auth        | Duplicate email registration                | Already-used email                         | 400 Bad Request                           | High     |
| TC-03 | Student Auth        | Weak password rejected                      | password = "123"                           | 400 Bad Request                           | High     |
| TC-04 | Student Auth        | Valid login returns JWT tokens              | Correct email + password                   | 200 OK, access + refresh tokens           | High     |
| TC-05 | Student Auth        | Wrong password rejected                     | Correct email, wrong password              | 401 Unauthorized                          | High     |
| TC-06 | Student Auth        | Profile requires auth                       | No Authorization header                    | 401 Unauthorized                          | High     |
| TC-07 | Student Auth        | Student cannot access admin list            | Student token → GET /api/students/         | 403 Forbidden                             | High     |
| TC-08 | Room Allocation     | Available rooms list                        | Auth student, GET /api/rooms/              | 200 OK, list of rooms with status         | High     |
| TC-09 | Room Allocation     | Admin allocates room                        | Admin token, student id + room id          | 201 Created, allocation with status=active| High     |
| TC-10 | Room Allocation     | Full room allocation blocked                | Room at full capacity                      | 400 Bad Request                           | High     |
| TC-11 | Room Allocation     | Student cannot allocate                     | Student token → POST /api/rooms/allocations| 403 Forbidden                             | High     |
| TC-12 | Room Allocation     | Room status updates after allocation        | Allocate last bed                          | room.status becomes 'full'                | Medium   |
| TC-13 | Fee Management      | Student views own fees                      | Auth student, GET /api/fees/               | 200 OK, own fee records only              | High     |
| TC-14 | Fee Management      | Mock payment marks fee paid                 | POST /api/fees/{id}/pay/                   | 200 OK, status='paid', receipt_no set     | High     |
| TC-15 | Fee Management      | Already-paid fee rejected                   | POST pay on paid fee                       | 400 Bad Request                           | High     |
| TC-16 | Fee Management      | Receipt PDF download                        | GET /api/fees/{id}/receipt/ (paid fee)     | 200 OK, Content-Type: application/pdf     | High     |
| TC-17 | Complaints          | Student submits complaint                   | category, priority, description            | 201 Created, status='submitted'           | High     |
| TC-18 | Complaints          | Student sees only own complaints            | Auth student, GET /api/complaints/         | Only own complaints returned              | High     |
| TC-19 | Complaints          | Admin updates complaint status              | PATCH status='in_progress'                 | 200 OK, complaint updated                 | High     |
| TC-20 | Complaints          | Resolved complaint gets timestamp           | PATCH status='resolved'                    | resolved_at != null                       | Medium   |
| TC-21 | Admin Dashboard     | Stats endpoint returns counts               | Admin GET /api/students/admin/stats/       | total_students, available_rooms, counts   | High     |
| TC-22 | Admin Dashboard     | Student denied admin stats                  | Student token → admin/stats/               | 403 Forbidden                             | High     |

## How to Run Tests

```bash
# Install dependencies
pip install pytest pytest-django model-bakery

# Configure pytest
# Create pytest.ini in project root:
# [pytest]
# DJANGO_SETTINGS_MODULE = hostel_mgmt.settings
# python_files = tests/test_*.py

# Run all tests
pytest tests/test_all.py -v

# Run a specific module
pytest tests/test_all.py::TestStudentRegistration -v

# Run with coverage
pip install pytest-cov
pytest --cov=. --cov-report=html
```
