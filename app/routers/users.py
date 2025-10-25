"""
Users router for user management operations.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.database import get_db
from app.auth import get_current_user, get_current_active_admin

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/", response_model=schemas.UserListResponse)
def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_admin)
):
    """
    Get all users (Admin only).
    
    Args:
        skip: Number to skip
        limit: Maximum to return
        db: Database session
        current_user: Authenticated admin user
        
    Returns:
        Paginated user list
    """
    users = crud.get_users(db=db, skip=skip, limit=limit)
    total = crud.get_users_count(db=db)
    
    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "items": users
    }


@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Get user by ID.
    
    Users can only view their own profile unless they are admin.
    
    Args:
        user_id: User ID
        db: Database session
        current_user: Authenticated user
        
    Returns:
        User object
        
    Raises:
        HTTPException: If user not found or unauthorized
    """
    # Non-admin users can only view their own profile
    if current_user.role != models.UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user"
        )
    
    user = crud.get_user(db, user_id=user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.post("/", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
    user: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_admin)
):
    """
    Create a new user (Admin only).
    
    Args:
        user: User creation data
        db: Database session
        current_user: Authenticated admin user
        
    Returns:
        Created user object
        
    Raises:
        HTTPException: If email already exists
    """
    # Check if user exists
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    return crud.create_user(db=db, user=user)


@router.put("/{user_id}", response_model=schemas.UserResponse)
def update_user(
    user_id: int,
    user_update: schemas.UserUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Update user.
    
    Users can update their own profile (except role).
    Admins can update any user.
    
    Args:
        user_id: User ID
        user_update: Update data
        db: Database session
        current_user: Authenticated user
        
    Returns:
        Updated user object
        
    Raises:
        HTTPException: If unauthorized or user not found
    """
    # Non-admin users can only update their own profile
    if current_user.role != models.UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    # Non-admin users cannot change their own role
    if current_user.role != models.UserRole.ADMIN and user_update.role is not None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot change your own role"
        )
    
    user = crud.update_user(db=db, user_id=user_id, user_update=user_update)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_active_admin)
):
    """
    Delete user (Admin only).
    
    Args:
        user_id: User ID
        db: Database session
        current_user: Authenticated admin user
        
    Raises:
        HTTPException: If user not found or trying to delete self
    """
    # Prevent admin from deleting themselves
    if current_user.id == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    success = crud.delete_user(db=db, user_id=user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
