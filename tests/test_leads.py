"""
Unit tests for lead CRUD operations.

Tests lead creation, retrieval, updating, deletion, and filtering.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from datetime import datetime

from app.main import app
from app.database import Base, get_db
from app.models import User, Lead
from app.auth import get_password_hash

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    """Override database dependency with test database."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


# Fixtures
@pytest.fixture(autouse=True)
def reset_database():
    """Reset database before each test."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def test_user():
    """Create a test user."""
    db = TestingSessionLocal()
    try:
        user = User(
            name="Test User",
            email="test@example.com",
            hashed_password=get_password_hash("password123"),
            role="Member"
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
    finally:
        db.close()


@pytest.fixture
def auth_token(test_user):
    """Get authentication token."""
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "password123"}
    )
    return response.json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """Get authorization headers."""
    return {"Authorization": f"Bearer {auth_token}"}


@pytest.fixture
def sample_lead_data():
    """Sample lead data for testing."""
    return {
        "company_name": "Test Corp",
        "website": "https://testcorp.com",
        "contact_name": "John Doe",
        "contact_title": "CEO",
        "email": "john@testcorp.com",
        "phone": "+1234567890",
        "location_city": "San Francisco",
        "location_state": "CA",
        "location_country": "USA",
        "industry": "Technology",
        "company_size": "50-200",
        "source": "LinkedIn",
        "tags": ["tech", "startup"]
    }


@pytest.fixture
def created_lead(test_user, sample_lead_data):
    """Create a test lead in database."""
    db = TestingSessionLocal()
    try:
        lead = Lead(
            user_id=test_user.id,
            **sample_lead_data
        )
        db.add(lead)
        db.commit()
        db.refresh(lead)
        return lead
    finally:
        db.close()


# Tests
class TestLeadCreation:
    """Test lead creation endpoint."""
    
    def test_create_lead_success(self, auth_headers, sample_lead_data):
        """Test successful lead creation."""
        response = client.post(
            "/api/leads/",
            json=sample_lead_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["company_name"] == sample_lead_data["company_name"]
        assert data["email"] == sample_lead_data["email"]
        assert "id" in data
        assert "created_at" in data
    
    def test_create_lead_minimal_data(self, auth_headers):
        """Test creating lead with minimal required fields."""
        minimal_data = {
            "company_name": "Minimal Corp"
        }
        response = client.post(
            "/api/leads/",
            json=minimal_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["company_name"] == "Minimal Corp"
    
    def test_create_lead_without_auth(self, sample_lead_data):
        """Test creating lead without authentication fails."""
        response = client.post("/api/leads/", json=sample_lead_data)
        
        assert response.status_code == 401
    
    def test_create_lead_invalid_email(self, auth_headers, sample_lead_data):
        """Test creating lead with invalid email."""
        sample_lead_data["email"] = "invalid-email"
        response = client.post(
            "/api/leads/",
            json=sample_lead_data,
            headers=auth_headers
        )
        
        # Should fail validation
        assert response.status_code == 422
    
    def test_create_lead_with_tags(self, auth_headers, sample_lead_data):
        """Test creating lead with tags."""
        response = client.post(
            "/api/leads/",
            json=sample_lead_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert "tags" in data
        assert "tech" in data["tags"]


class TestLeadRetrieval:
    """Test lead retrieval endpoints."""
    
    def test_get_all_leads(self, auth_headers, created_lead):
        """Test retrieving all leads."""
        response = client.get("/api/leads/", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 1
        assert "total" in data
    
    def test_get_lead_by_id(self, auth_headers, created_lead):
        """Test retrieving specific lead by ID."""
        response = client.get(
            f"/api/leads/{created_lead.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == created_lead.id
        assert data["company_name"] == created_lead.company_name
    
    def test_get_nonexistent_lead(self, auth_headers):
        """Test retrieving non-existent lead."""
        response = client.get("/api/leads/99999", headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_get_leads_without_auth(self):
        """Test retrieving leads without authentication."""
        response = client.get("/api/leads/")
        
        assert response.status_code == 401


class TestLeadFiltering:
    """Test lead filtering and search."""
    
    def test_filter_by_company_name(self, auth_headers, created_lead):
        """Test filtering leads by company name."""
        response = client.get(
            "/api/leads/",
            params={"company_name": "Test Corp"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 1
        assert data["items"][0]["company_name"] == "Test Corp"
    
    def test_filter_by_location(self, auth_headers, created_lead):
        """Test filtering leads by location."""
        response = client.get(
            "/api/leads/",
            params={"location_city": "San Francisco"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) >= 1
    
    def test_filter_by_source(self, auth_headers, created_lead):
        """Test filtering leads by source."""
        response = client.get(
            "/api/leads/",
            params={"source": "LinkedIn"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(item["source"] == "LinkedIn" for item in data["items"])
    
    def test_filter_by_tags(self, auth_headers, created_lead):
        """Test filtering leads by tags."""
        response = client.get(
            "/api/leads/",
            params={"tags": "tech"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        # Implementation depends on tags handling
    
    def test_search_leads(self, auth_headers, created_lead):
        """Test searching leads with query string."""
        response = client.get(
            "/api/leads/",
            params={"q": "Test"},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        # Should find leads matching "Test"


class TestLeadUpdate:
    """Test lead update endpoint."""
    
    def test_update_lead_success(self, auth_headers, created_lead):
        """Test successful lead update."""
        update_data = {
            "company_name": "Updated Corp",
            "email": "updated@testcorp.com"
        }
        response = client.put(
            f"/api/leads/{created_lead.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["company_name"] == "Updated Corp"
        assert data["email"] == "updated@testcorp.com"
    
    def test_update_lead_partial(self, auth_headers, created_lead):
        """Test partial lead update."""
        update_data = {"contact_name": "Jane Doe"}
        response = client.put(
            f"/api/leads/{created_lead.id}",
            json=update_data,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["contact_name"] == "Jane Doe"
        assert data["company_name"] == created_lead.company_name
    
    def test_update_nonexistent_lead(self, auth_headers):
        """Test updating non-existent lead."""
        response = client.put(
            "/api/leads/99999",
            json={"company_name": "Updated"},
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_update_lead_without_auth(self, created_lead):
        """Test updating lead without authentication."""
        response = client.put(
            f"/api/leads/{created_lead.id}",
            json={"company_name": "Updated"}
        )
        
        assert response.status_code == 401


class TestLeadDeletion:
    """Test lead deletion endpoint."""
    
    def test_delete_lead_success(self, auth_headers, created_lead):
        """Test successful lead deletion."""
        response = client.delete(
            f"/api/leads/{created_lead.id}",
            headers=auth_headers
        )
        
        assert response.status_code == 204
        
        # Verify lead is deleted
        get_response = client.get(
            f"/api/leads/{created_lead.id}",
            headers=auth_headers
        )
        assert get_response.status_code == 404
    
    def test_delete_nonexistent_lead(self, auth_headers):
        """Test deleting non-existent lead."""
        response = client.delete("/api/leads/99999", headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_delete_lead_without_auth(self, created_lead):
        """Test deleting lead without authentication."""
        response = client.delete(f"/api/leads/{created_lead.id}")
        
        assert response.status_code == 401


class TestLeadStats:
    """Test lead statistics endpoints."""
    
    def test_get_lead_stats(self, auth_headers, created_lead):
        """Test retrieving lead statistics."""
        response = client.get("/api/leads/stats/overview", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "total_leads" in data
        assert data["total_leads"] >= 1
    
    def test_get_stats_without_auth(self):
        """Test retrieving stats without authentication."""
        response = client.get("/api/leads/stats/overview")
        
        assert response.status_code == 401


class TestLeadExport:
    """Test lead export functionality."""
    
    def test_export_leads_csv(self, auth_headers, created_lead):
        """Test exporting leads to CSV."""
        response = client.get("/api/leads/export/csv", headers=auth_headers)
        
        assert response.status_code == 200
        assert "text/csv" in response.headers["content-type"]
    
    def test_export_empty_leads(self, auth_headers):
        """Test exporting when no leads exist."""
        response = client.get("/api/leads/export/csv", headers=auth_headers)
        
        # Should return empty CSV or appropriate response
        assert response.status_code in [200, 204]


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
