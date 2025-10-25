# 🧪 VOK LeadGen - Testing & Verification Guide

## Quick Test Checklist

Run through these tests to verify your installation is working correctly.

---

## ✅ 1. Service Health Checks

### Check all services are running:
```powershell
docker-compose ps
```

**Expected Output**: All services should show "Up" status
- vok_leadgen_db
- vok_leadgen_redis
- vok_leadgen_backend
- vok_leadgen_celery_worker
- vok_leadgen_celery_beat

### Test API Health:
```powershell
Invoke-RestMethod http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "app": "VOK LeadGen",
  "version": "1.0.0",
  "environment": "development"
}
```

---

## ✅ 2. Database Connection Test

### Access PostgreSQL:
```powershell
docker-compose exec db psql -U vok_user -d vok_leadgen
```

### Run test query:
```sql
-- Check tables exist
\dt

-- Expected: leads, users, email_logs, scraping_jobs
```

Exit with `\q`

---

## ✅ 3. Authentication Tests

### Test 1: Register User

```powershell
$body = @{
    name = "Test User"
    email = "testuser@example.com"
    password = "testpass123"
    role = "Operator"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/auth/register" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

**Expected**: User object returned with ID

### Test 2: Login

```powershell
$loginBody = "username=testuser@example.com&password=testpass123"

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/auth/login" `
  -Method Post `
  -ContentType "application/x-www-form-urlencoded" `
  -Body $loginBody

$token = $response.access_token
Write-Host "Token: $token"
```

**Expected**: Access token returned

### Test 3: Get Current User

```powershell
$headers = @{ "Authorization" = "Bearer $token" }

Invoke-RestMethod -Uri "http://localhost:8000/api/auth/me" `
  -Headers $headers
```

**Expected**: Your user information

---

## ✅ 4. Lead Management Tests

### Test 1: Create Lead

```powershell
$leadData = @{
    company_name = "Test Company Inc"
    website = "https://testcompany.com"
    contact_name = "John Doe"
    contact_title = "CEO"
    location_city = "San Francisco"
    location_area = "Bay Area"
    email_found = "john@testcompany.com"
    source = "Manual"
    notes = "Test lead created via API"
} | ConvertTo-Json

$lead = Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
  -Method Post `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $leadData

$leadId = $lead.id
Write-Host "Created lead ID: $leadId"
```

**Expected**: Lead object with ID

### Test 2: Get All Leads

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
  -Headers $headers
```

**Expected**: List of leads with pagination info

### Test 3: Get Single Lead

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/$leadId" `
  -Headers $headers
```

**Expected**: Lead details

### Test 4: Update Lead

```powershell
$updateData = @{
    outreach_status = "Contacted"
    notes = "Updated via API test"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/leads/$leadId" `
  -Method Put `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $updateData
```

**Expected**: Updated lead object

### Test 5: Filter Leads

```powershell
# Get leads in San Francisco
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?city=San Francisco" `
  -Headers $headers

# Get leads with email
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?has_email=true" `
  -Headers $headers

# Search leads
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?search=Test Company" `
  -Headers $headers
```

**Expected**: Filtered results

### Test 6: Get Statistics

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/leads/stats/overview" `
  -Headers $headers
```

**Expected**: Statistics object with counts

### Test 7: Export CSV

```powershell
Invoke-WebRequest -Uri "http://localhost:8000/api/leads/export/csv" `
  -Headers $headers `
  -OutFile "leads_export.csv"

Get-Content leads_export.csv
```

**Expected**: CSV file with lead data

---

## ✅ 5. Bulk Operations Tests

### Create Multiple Leads

```powershell
# Create 3 test leads
1..3 | ForEach-Object {
    $data = @{
        company_name = "Company $_ Inc"
        website = "https://company$_.com"
        contact_name = "Contact $_"
        location_city = "New York"
        source = "Manual"
    } | ConvertTo-Json
    
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
      -Method Post `
      -Headers $headers `
      -ContentType "application/json" `
      -Body $data
}
```

### Bulk Update

```powershell
# Get IDs of leads in New York
$nyLeads = Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?city=New York" `
  -Headers $headers

$leadIds = $nyLeads.items | Select-Object -ExpandProperty id

$bulkUpdate = @{
    lead_ids = $leadIds
    updates = @{
        outreach_status = "Contacted"
        tags = @("bulk-test")
    }
} | ConvertTo-Json -Depth 3

Invoke-RestMethod -Uri "http://localhost:8000/api/leads/bulk-update" `
  -Method Post `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $bulkUpdate
```

**Expected**: Success message with count

---

## ✅ 6. Email Validation Tests (Utility)

These tests verify the email validation utilities work:

```powershell
# Start Python in backend container
docker-compose exec backend python
```

```python
from app.utils.email_verify import validate_email, is_disposable

# Test valid email
result = validate_email("test@gmail.com")
print(result)
# Expected: {'valid': True, 'confidence': 'High', ...}

# Test invalid email
result = validate_email("invalid-email")
print(result)
# Expected: {'valid': False, 'format_valid': False, ...}

# Test disposable email
print(is_disposable("test@tempmail.com"))
# Expected: True

exit()
```

---

## ✅ 7. Deduplication Tests

### Create Duplicate Leads

```powershell
# Create lead 1
$lead1 = @{
    company_name = "Duplicate Corp"
    email_found = "contact@duplicatecorp.com"
    source = "Manual"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
  -Method Post `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $lead1

# Create lead 2 (duplicate email)
$lead2 = @{
    company_name = "Duplicate Corp LLC"
    email_found = "contact@duplicatecorp.com"
    source = "LinkedIn"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
  -Method Post `
  -Headers $headers `
  -ContentType "application/json" `
  -Body $lead2
```

### Test Deduplication

```powershell
docker-compose exec backend python
```

```python
from app.database import SessionLocal
from app.utils.deduplicate import deduplicate_by_email

db = SessionLocal()
removed = deduplicate_by_email(db)
print(f"Removed {removed} duplicates")
db.close()
exit()
```

**Expected**: 1 duplicate removed

---

## ✅ 8. User Management Tests (Admin Required)

### Create Admin User First

```powershell
docker-compose exec backend python -m app.scripts.create_admin
# Follow prompts to create admin
```

### Login as Admin

```powershell
$adminLogin = "username=admin@vokpartners.com&password=yourpassword"

$adminResponse = Invoke-RestMethod -Uri "http://localhost:8000/api/auth/login" `
  -Method Post `
  -ContentType "application/x-www-form-urlencoded" `
  -Body $adminLogin

$adminToken = $adminResponse.access_token
$adminHeaders = @{ "Authorization" = "Bearer $adminToken" }
```

### List All Users

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/users/" `
  -Headers $adminHeaders
```

### Create New User (Admin)

```powershell
$newUser = @{
    name = "Manager User"
    email = "manager@vokpartners.com"
    password = "manager123"
    role = "Manager"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/api/users/" `
  -Method Post `
  -Headers $adminHeaders `
  -ContentType "application/json" `
  -Body $newUser
```

---

## ✅ 9. API Documentation Tests

### Open Swagger UI
Navigate to: http://localhost:8000/docs

**Tests:**
1. ✅ Page loads successfully
2. ✅ All endpoints are listed
3. ✅ "Authorize" button is visible
4. ✅ Can expand endpoint sections
5. ✅ Schemas are visible at bottom

### Open ReDoc
Navigate to: http://localhost:8000/redoc

**Tests:**
1. ✅ Alternative docs render
2. ✅ Search functionality works
3. ✅ Examples are shown

---

## ✅ 10. Database Integrity Tests

```powershell
docker-compose exec db psql -U vok_user -d vok_leadgen
```

### Test Foreign Keys

```sql
-- Insert email log for non-existent lead (should fail)
INSERT INTO email_logs (lead_id, campaign_name, email_subject, email_body)
VALUES (99999, 'Test', 'Test', 'Test');
-- Expected: ERROR: foreign key violation

-- Delete lead with email logs (should cascade)
SELECT id FROM leads LIMIT 1;  -- Note the ID
DELETE FROM leads WHERE id = [noted_id];
-- Check email logs were deleted
SELECT * FROM email_logs WHERE lead_id = [noted_id];
-- Expected: No rows
```

### Test Constraints

```sql
-- Try invalid enum value
UPDATE leads SET outreach_status = 'InvalidStatus' WHERE id = 1;
-- Expected: ERROR: invalid input value

-- Test unique email constraint for users
INSERT INTO users (name, email, password, role)
VALUES ('Test', 'admin@vokpartners.com', 'hash', 'Operator');
-- Expected: ERROR: duplicate key value
```

Exit: `\q`

---

## ✅ 11. Performance Tests

### Create 100 Leads

```powershell
$headers = @{ "Authorization" = "Bearer $token" }

1..100 | ForEach-Object {
    $data = @{
        company_name = "Performance Test Company $_"
        location_city = "City $(Get-Random -Minimum 1 -Maximum 10)"
        source = "Manual"
    } | ConvertTo-Json
    
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
      -Method Post `
      -Headers $headers `
      -ContentType "application/json" `
      -Body $data | Out-Null
    
    if ($_ % 10 -eq 0) { Write-Host "Created $_ leads..." }
}
```

### Test Pagination

```powershell
# Get first page
Measure-Command {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?skip=0&limit=50" `
      -Headers $headers
}
# Note the time

# Get with filters
Measure-Command {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?city=City 5&has_email=false" `
      -Headers $headers
}
```

**Expected**: Responses < 500ms

---

## ✅ 12. Error Handling Tests

### Test Invalid Requests

```powershell
# Missing required field
$invalid = @{
    website = "https://test.com"
    # Missing company_name
} | ConvertTo-Json

try {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
      -Method Post `
      -Headers $headers `
      -ContentType "application/json" `
      -Body $invalid
} catch {
    Write-Host "Expected error: " $_.Exception.Message
}

# Invalid email format
$invalidEmail = @{
    company_name = "Test"
    email_found = "not-an-email"
} | ConvertTo-Json

try {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" `
      -Method Post `
      -Headers $headers `
      -ContentType "application/json" `
      -Body $invalidEmail
} catch {
    Write-Host "Expected error: " $_.Exception.Message
}
```

### Test Authentication Errors

```powershell
# No token
try {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/"
} catch {
    Write-Host "Expected 401: " $_.Exception.Message
}

# Invalid token
$badHeaders = @{ "Authorization" = "Bearer invalid-token" }
try {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/" -Headers $badHeaders
} catch {
    Write-Host "Expected 401: " $_.Exception.Message
}
```

---

## ✅ 13. Cleanup Test Data

### Delete Test Leads

```powershell
# Get all test leads
$testLeads = Invoke-RestMethod -Uri "http://localhost:8000/api/leads/?search=Test" `
  -Headers $headers

# Delete each
$testLeads.items | ForEach-Object {
    Invoke-RestMethod -Uri "http://localhost:8000/api/leads/$($_.id)" `
      -Method Delete `
      -Headers $headers
}
```

---

## 📊 Test Results Summary

Create a checklist as you go:

```
✅ Services Running
✅ API Health Check
✅ Database Connection
✅ User Registration
✅ User Login
✅ Create Lead
✅ Read Leads
✅ Update Lead
✅ Delete Lead
✅ Filter Leads
✅ Export CSV
✅ Bulk Operations
✅ Email Validation
✅ Deduplication
✅ User Management (Admin)
✅ API Documentation
✅ Database Integrity
✅ Performance (100+ leads)
✅ Error Handling
```

---

## 🐛 Troubleshooting Test Failures

### "Connection refused"
```powershell
# Check if backend is running
docker-compose ps backend

# Check logs
docker-compose logs backend

# Restart
docker-compose restart backend
```

### "Authentication failed"
```powershell
# Verify token is set
Write-Host $token

# Login again
$response = Invoke-RestMethod -Uri "http://localhost:8000/api/auth/login" `
  -Method Post `
  -ContentType "application/x-www-form-urlencoded" `
  -Body "username=testuser@example.com&password=testpass123"
$token = $response.access_token
```

### "Database error"
```powershell
# Check PostgreSQL logs
docker-compose logs db

# Restart database
docker-compose restart db

# Rebuild if needed
docker-compose down -v
docker-compose up -d
```

---

## ✅ All Tests Passed?

**Congratulations! Your VOK LeadGen platform is fully functional!**

You can now:
- Build the scraping modules
- Integrate email enrichment APIs
- Create the frontend dashboard
- Deploy to production

**Next**: See BUILD_SUMMARY.md for what to build next!
