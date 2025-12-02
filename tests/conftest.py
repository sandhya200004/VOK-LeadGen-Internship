"""
Pytest configuration and shared fixtures.

Provides common test fixtures, database setup, and configuration.
"""

import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.models import User, Lead
from app.auth import get_password_hash

# Set test environment
os.environ["ENVIRONMENT"] = "testing"
os.environ["DEBUG"] = "True"

# Test database URL
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine
test_engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

# Create test session factory
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="session")
def engine():
    """Create test database engine."""
    return test_engine


@pytest.fixture(scope="session")
def tables(engine):
    """Create all tables for testing."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(engine, tables):
    """Create a new database session for a test."""
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def override_get_db(db_session):
    """Override the get_db dependency."""
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass
    return _override_get_db


# Common test data fixtures
@pytest.fixture
def test_user_data():
    """Basic test user data."""
    return {
        "name": "Test User",
        "email": "test@example.com",
        "password": "TestPassword123!",
        "role": "Member"
    }


@pytest.fixture
def test_admin_data():
    """Admin user data."""
    return {
        "name": "Admin User",
        "email": "admin@example.com",
        "password": "AdminPassword123!",
        "role": "Admin"
    }


@pytest.fixture
def sample_lead_data():
    """Sample lead data."""
    return {
        "company_name": "Tech Solutions Inc",
        "website": "https://techsolutions.com",
        "contact_name": "John Smith",
        "contact_title": "CTO",
        "email": "john.smith@techsolutions.com",
        "phone": "+1-555-0123",
        "location_city": "San Francisco",
        "location_state": "California",
        "location_country": "USA",
        "industry": "Software",
        "company_size": "50-200",
        "source": "LinkedIn",
        "confidence_score": 85,
        "tags": ["software", "b2b", "saas"],
        "notes": "High-value prospect"
    }


@pytest.fixture
def multiple_leads_data():
    """Multiple lead data for bulk testing."""
    return [
        {
            "company_name": f"Company {i}",
            "website": f"https://company{i}.com",
            "contact_name": f"Contact {i}",
            "email": f"contact{i}@company{i}.com",
            "location_city": "New York" if i % 2 == 0 else "Los Angeles",
            "source": "LinkedIn" if i % 3 == 0 else "Google Maps",
            "confidence_score": 70 + (i % 30)
        }
        for i in range(1, 11)
    ]


# Authentication helpers
@pytest.fixture
def test_user(db_session, test_user_data):
    """Create and return a test user."""
    user = User(
        name=test_user_data["name"],
        email=test_user_data["email"],
        hashed_password=get_password_hash(test_user_data["password"]),
        role=test_user_data["role"]
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_admin(db_session, test_admin_data):
    """Create and return an admin user."""
    admin = User(
        name=test_admin_data["name"],
        email=test_admin_data["email"],
        hashed_password=get_password_hash(test_admin_data["password"]),
        role=test_admin_data["role"]
    )
    db_session.add(admin)
    db_session.commit()
    db_session.refresh(admin)
    return admin


@pytest.fixture
def auth_headers(client, test_user, test_user_data):
    """Get authentication headers for test user."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client, test_admin, test_admin_data):
    """Get authentication headers for admin user."""
    response = client.post(
        "/api/auth/login",
        json={
            "email": test_admin_data["email"],
            "password": test_admin_data["password"]
        }
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


# Test data cleanup
@pytest.fixture(autouse=True)
def reset_database(db_session):
    """Clean database between tests."""
    yield
    # Cleanup after test
    for table in reversed(Base.metadata.sorted_tables):
        db_session.execute(table.delete())
    db_session.commit()


# Mock external services
@pytest.fixture
def mock_hunter_io(monkeypatch):
    """Mock Hunter.io API responses."""
    class MockHunterResponse:
        def __init__(self, email, confidence):
            self.email = email
            self.confidence = confidence
    
    def mock_find_email(*args, **kwargs):
        return MockHunterResponse("test@example.com", 95)
    
    monkeypatch.setattr("app.enrichment.hunter_io.find_email", mock_find_email)
    return mock_find_email


@pytest.fixture
def mock_playwright(monkeypatch):
    """Mock Playwright for scraping tests."""
    class MockBrowser:
        async def new_context(self):
            return MockContext()
        
        async def close(self):
            pass
    
    class MockContext:
        async def new_page(self):
            return MockPage()
        
        async def close(self):
            pass
    
    class MockPage:
        async def goto(self, url):
            pass
        
        async def content(self):
            return "<html><body>Mock content</body></html>"
        
        async def close(self):
            pass
    
    async def mock_chromium_launch(*args, **kwargs):
        return MockBrowser()
    
    monkeypatch.setattr(
        "playwright.async_api._generated.Playwright.chromium.launch",
        mock_chromium_launch
    )


# Pytest configuration
def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )
    config.addinivalue_line(
        "markers", "scraper: marks tests for scraping functionality"
    )


# Custom assertions
def assert_valid_lead(lead_data):
    """Assert that lead data has required fields."""
    assert "id" in lead_data
    assert "company_name" in lead_data
    assert "created_at" in lead_data
    assert "updated_at" in lead_data


def assert_valid_user(user_data):
    """Assert that user data has required fields."""
    assert "id" in user_data
    assert "email" in user_data
    assert "name" in user_data
    assert "role" in user_data
    assert "hashed_password" not in user_data  # Should never expose password


# Helper functions for tests
def create_test_leads(db_session, user_id, count=5):
    """Create multiple test leads."""
    leads = []
    for i in range(count):
        lead = Lead(
            user_id=user_id,
            company_name=f"Test Company {i}",
            email=f"contact{i}@company.com",
            source="Test",
            confidence_score=70 + i
        )
        db_session.add(lead)
        leads.append(lead)
    
    db_session.commit()
    for lead in leads:
        db_session.refresh(lead)
    
    return leads
