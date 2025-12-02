# Contributing to Triverse Solutions LeadGen

Thank you for your interest in contributing to VOK-LeadGen! We welcome contributions from the community.

## Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)

## Code of Conduct

### Our Pledge
We are committed to providing a welcoming and inspiring community for all. We pledge to:
- Be respectful and inclusive
- Welcome newcomers and help them learn
- Accept constructive criticism gracefully
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior
- Harassment, discrimination, or offensive comments
- Trolling, insulting/derogatory comments
- Public or private harassment
- Publishing others' private information without permission
- Other conduct which could reasonably be considered inappropriate

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+ (for frontend)
- PostgreSQL 14+
- Redis 7+
- Git

### Fork and Clone
```bash
# Fork the repository on GitHub
# Then clone your fork
git clone https://github.com/YOUR_USERNAME/VOK-LeadGen.git
cd VOK-LeadGen

# Add upstream remote
git remote add upstream https://github.com/Vrajm12/VOK-LeadGen.git
```

## Development Setup

### Backend Setup
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows
.\venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt

# Install Playwright browsers
playwright install chromium

# Copy environment file
cp .env.example .env
# Edit .env with your local configuration

# Initialize database
python initialize_db.py

# Run backend
uvicorn app.main:app --reload
```

### Frontend Setup
```bash
cd frontend/frontend

# Install dependencies
npm install

# Copy environment file
cp .env.local.example .env.local
# Edit .env.local

# Run development server
npm run dev
```

### Running Tests
```bash
# Backend tests
pytest

# Frontend tests
cd frontend/frontend
npm test

# Run specific test
pytest tests/test_auth.py -v

# Run with coverage
pytest --cov=app tests/
```

## How to Contribute

### 1. Create an Issue
Before starting work, create or find an issue describing what you want to do:
- Bug fix: Describe the bug and how to reproduce it
- Feature: Describe the feature and why it's needed
- Enhancement: Explain what you want to improve

### 2. Create a Branch
```bash
# Update your fork
git checkout main
git pull upstream main

# Create feature branch
git checkout -b feature/your-feature-name

# Or for bug fixes
git checkout -b fix/bug-description
```

### 3. Make Your Changes
- Write clean, readable code
- Follow coding standards (see below)
- Add tests for new functionality
- Update documentation as needed

### 4. Commit Your Changes
```bash
# Stage changes
git add .

# Commit with descriptive message
git commit -m "feat: add email validation to lead creation"

# Use conventional commits:
# feat: new feature
# fix: bug fix
# docs: documentation changes
# style: formatting, missing semi colons, etc.
# refactor: code restructuring
# test: adding tests
# chore: maintenance tasks
```

### 5. Push and Create Pull Request
```bash
# Push to your fork
git push origin feature/your-feature-name

# Create Pull Request on GitHub
# Fill in the PR template with details
```

## Coding Standards

### Python (Backend)

#### Style Guide
- Follow PEP 8
- Use Black for formatting: `black app/`
- Use Flake8 for linting: `flake8 app/`
- Use type hints: `mypy app/`

#### Example
```python
from typing import List, Optional
from pydantic import BaseModel

class LeadSchema(BaseModel):
    """Schema for lead data."""
    
    company_name: str
    email: Optional[str] = None
    tags: List[str] = []
    
    class Config:
        """Pydantic configuration."""
        from_attributes = True


async def create_lead(
    db: Session,
    lead: LeadSchema,
    user_id: int
) -> Lead:
    """
    Create a new lead in the database.
    
    Args:
        db: Database session
        lead: Lead data
        user_id: ID of user creating the lead
        
    Returns:
        Created lead object
        
    Raises:
        ValueError: If validation fails
    """
    # Implementation
    pass
```

#### Project Structure
```python
# Imports order
# 1. Standard library
import os
from typing import List

# 2. Third-party packages
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

# 3. Local imports
from app.database import get_db
from app.models import Lead
from app.schemas import LeadCreate
```

### TypeScript (Frontend)

#### Style Guide
- Use ESLint: `npm run lint`
- Use Prettier: `npm run format`
- Follow React best practices
- Use TypeScript strict mode

#### Example
```typescript
import { useState, useEffect } from 'react';
import { Lead } from '@/types';
import { api } from '@/lib/api';

interface LeadListProps {
  userId: string;
  onLeadClick?: (lead: Lead) => void;
}

export const LeadList: React.FC<LeadListProps> = ({ userId, onLeadClick }) => {
  const [leads, setLeads] = useState<Lead[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchLeads = async () => {
      try {
        const data = await api.getLeads({ userId });
        setLeads(data);
      } catch (error) {
        console.error('Failed to fetch leads:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchLeads();
  }, [userId]);

  if (loading) return <Spinner />;

  return (
    <div className="space-y-4">
      {leads.map((lead) => (
        <LeadCard 
          key={lead.id} 
          lead={lead}
          onClick={() => onLeadClick?.(lead)}
        />
      ))}
    </div>
  );
};
```

### Naming Conventions

#### Python
```python
# Files: snake_case
user_service.py

# Classes: PascalCase
class LeadManager:
    pass

# Functions/Methods: snake_case
def calculate_score():
    pass

# Constants: UPPER_SNAKE_CASE
MAX_RETRIES = 3

# Private: _leading_underscore
def _internal_helper():
    pass
```

#### TypeScript
```typescript
// Files: kebab-case
user-service.ts

// Components: PascalCase
const LeadCard = () => {};

// Functions: camelCase
const calculateScore = () => {};

// Constants: UPPER_SNAKE_CASE
const MAX_RETRIES = 3;

// Interfaces/Types: PascalCase
interface LeadData {}
type LeadStatus = 'active' | 'inactive';
```

## Testing Guidelines

### Backend Tests (Pytest)

#### Structure
```
tests/
  ├── conftest.py           # Fixtures
  ├── test_auth.py          # Authentication tests
  ├── test_leads.py         # Lead CRUD tests
  ├── test_scraper.py       # Scraper tests
  └── test_enrichment.py    # Enrichment tests
```

#### Example Test
```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_create_lead(auth_token):
    """Test lead creation endpoint."""
    response = client.post(
        "/api/leads/",
        json={
            "company_name": "Test Corp",
            "email": "test@example.com"
        },
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["company_name"] == "Test Corp"
    assert "id" in data


@pytest.fixture
def auth_token():
    """Fixture for authentication token."""
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "password"}
    )
    return response.json()["access_token"]
```

### Frontend Tests (Jest/React Testing Library)

```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { LeadList } from './lead-list';

describe('LeadList', () => {
  it('renders leads correctly', async () => {
    const mockLeads = [
      { id: '1', company_name: 'Test Corp', email: 'test@example.com' }
    ];

    render(<LeadList userId="user-1" />);

    const leadItem = await screen.findByText('Test Corp');
    expect(leadItem).toBeInTheDocument();
  });

  it('calls onLeadClick when lead is clicked', async () => {
    const handleClick = jest.fn();
    
    render(<LeadList userId="user-1" onLeadClick={handleClick} />);

    const leadCard = await screen.findByRole('button');
    fireEvent.click(leadCard);

    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

### Test Coverage Requirements
- Minimum 80% code coverage for new features
- All critical paths must be tested
- Edge cases and error conditions included

## Pull Request Process

### Before Submitting
- [ ] Code follows style guidelines
- [ ] Tests added and passing
- [ ] Documentation updated
- [ ] No console.log or debug statements
- [ ] No merge conflicts with main
- [ ] Commits follow conventional commit format

### PR Template
When creating a PR, include:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe how you tested the changes

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-reviewed the code
- [ ] Commented hard-to-understand areas
- [ ] Updated documentation
- [ ] Added tests that prove fix/feature works
- [ ] All tests passing locally
- [ ] No new warnings introduced

## Screenshots (if applicable)
Add screenshots for UI changes

## Related Issues
Fixes #123
Related to #456
```

### Review Process
1. **Automated Checks**: CI/CD runs tests and linters
2. **Code Review**: At least 1 approval required
3. **Testing**: Reviewer tests functionality
4. **Merge**: Squash and merge once approved

### After Merge
- Delete your feature branch
- Update your local repository
- Close related issues

## Reporting Bugs

### Before Reporting
- Search existing issues to avoid duplicates
- Test on the latest version
- Gather necessary information

### Bug Report Template
```markdown
**Describe the bug**
Clear and concise description

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What you expected to happen

**Screenshots**
If applicable, add screenshots

**Environment:**
- OS: [e.g., Windows 11]
- Python version: [e.g., 3.11]
- Browser: [e.g., Chrome 120]

**Additional context**
Any other information
```

## Feature Requests

### Feature Request Template
```markdown
**Is your feature request related to a problem?**
Clear description of the problem

**Describe the solution you'd like**
Clear description of what you want to happen

**Describe alternatives you've considered**
Alternative solutions or features

**Additional context**
Mockups, examples, or references
```

## Documentation

### When to Update Documentation
- New features added
- API changes
- Configuration changes
- Deployment process changes

### Documentation Structure
- `README.md`: Project overview and quick start
- `DEPLOYMENT_GUIDE.md`: Production deployment
- `API_DOCS.md`: API endpoints and examples
- Code comments: Complex logic and algorithms

## Community

### Communication Channels
- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: Questions and ideas
- **Pull Requests**: Code contributions

### Getting Help
- Check existing documentation
- Search closed issues
- Ask in GitHub Discussions
- Tag maintainers when stuck

## Recognition

### Contributors
All contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Acknowledged in documentation

### Types of Contributions
We value all types of contributions:
- 💻 Code contributions
- 📖 Documentation improvements
- 🐛 Bug reports
- 💡 Feature suggestions
- 🎨 Design improvements
- 🧪 Testing and QA
- 📢 Community support

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Questions?

If you have questions about contributing, please:
1. Check this document first
2. Search existing issues/discussions
3. Create a new discussion
4. Tag @maintainers for urgent issues

---

**Thank you for contributing to Triverse Solutions LeadGen!** 🎉

Last Updated: December 2, 2025
