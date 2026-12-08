
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.auth import get_current_user
from backend.database import get_db
from backend.models.database_models import Brief, Project, User
from backend.models.schemas import ProjectBrief, Requirement


router = APIRouter()
logger = logging.getLogger(__name__)


# --------------------------------------------------
# REQUEST AND RESPONSE MODELS
# --------------------------------------------------

class ProjectCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    title: str = Field(min_length=1, max_length=255)
    original_request: str = Field(min_length=10, max_length=10000)


class ProjectUpdate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=255
    )

    original_request: str | None = Field(
        default=None,
        min_length=10,
        max_length=10000
    )


class ProjectResponse(BaseModel):
    id: int
    title: str
    original_request: str
    user_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BriefResponse(BaseModel):
    id: int
    project_id: int
    project_overview: str
    confirmed_scope: list[Requirement]
    unclear_requirements: list[Requirement]
    missing_information: list[str]
    clarification_questions: list[str]
    timeline: str
    responsibilities: str
    acceptance_criteria: list[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def find_user_project(
    project_id: int,
    db: Session,
    user_id: int
):
    project = db.query(Project).filter(
        Project.id == project_id,
        Project.user_id == user_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found."
        )

    return project


def commit_database_changes(
    db: Session,
    operation: str
):
    try:
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database error during %s.",
            operation
        )

        raise HTTPException(
            status_code=500,
            detail="Database operation failed. Please try again."
        )


# --------------------------------------------------
# CREATE PROJECT
# --------------------------------------------------

@router.post(
    "/projects",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED
)
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = Project(
        title=data.title,
        original_request=data.original_request,
        user_id=current_user.id
    )

    db.add(project)

    commit_database_changes(db, "project creation")

    db.refresh(project)

    return project


# --------------------------------------------------
# LIST USER PROJECTS
# --------------------------------------------------

@router.get(
    "/projects",
    response_model=list[ProjectResponse]
)
def list_projects(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return (
        db.query(Project)
        .filter(Project.user_id == current_user.id)
        .order_by(Project.created_at.desc())
        .all()
    )


# --------------------------------------------------
# GET SINGLE PROJECT
# --------------------------------------------------

@router.get(
    "/projects/{project_id}",
    response_model=ProjectResponse
)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return find_user_project(
        project_id,
        db,
        current_user.id
    )


# --------------------------------------------------
# UPDATE PROJECT
# --------------------------------------------------

@router.put(
    "/projects/{project_id}",
    response_model=ProjectResponse
)
def update_project(
    project_id: int,
    data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = find_user_project(
        project_id,
        db,
        current_user.id
    )

    updates = data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No update details provided."
        )

    # Explicit null values are not accepted.
    for key, value in updates.items():

        if value is None:
            raise HTTPException(
                status_code=400,
                detail=f"{key} cannot be null."
            )

        if isinstance(value, str) and not value.strip():
            raise HTTPException(
                status_code=400,
                detail=f"{key} cannot be empty."
            )

    for key, value in updates.items():
        setattr(project, key, value)

    commit_database_changes(db, "project update")

    db.refresh(project)

    return project


# --------------------------------------------------
# DELETE PROJECT
# --------------------------------------------------

@router.delete(
    "/projects/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = find_user_project(
        project_id,
        db,
        current_user.id
    )

    try:
        db.query(Brief).filter(
            Brief.project_id == project_id
        ).delete(synchronize_session=False)

        db.delete(project)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        logger.exception("Database error during project deletion.")

        raise HTTPException(
            status_code=500,
            detail="Could not delete project. Please try again."
        )


# --------------------------------------------------
# SAVE BRIEF VERSION
# --------------------------------------------------

@router.post(
    "/projects/{project_id}/briefs",
    response_model=BriefResponse,
    status_code=status.HTTP_201_CREATED
)
def save_brief(
    project_id: int,
    data: ProjectBrief,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    find_user_project(
        project_id,
        db,
        current_user.id
    )

    brief_data = data.model_dump()

    brief = Brief(
        project_id=project_id,
        project_overview=brief_data["project_overview"],
        confirmed_scope=brief_data["confirmed_scope"],
        unclear_requirements=brief_data["unclear_requirements"],
        missing_information=brief_data["missing_information"],
        clarification_questions=brief_data["clarification_questions"],
        timeline=brief_data["timeline"],
        responsibilities=brief_data["responsibilities"],
        acceptance_criteria=brief_data["acceptance_criteria"]
    )

    db.add(brief)

    commit_database_changes(db, "brief creation")

    db.refresh(brief)

    return brief


# --------------------------------------------------
# GET SAVED BRIEF VERSIONS
# --------------------------------------------------

@router.get(
    "/projects/{project_id}/briefs",
    response_model=list[BriefResponse]
)
def get_saved_briefs(
    project_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    find_user_project(
        project_id,
        db,
        current_user.id
    )

    return (
        db.query(Brief)
        .filter(Brief.project_id == project_id)
        .order_by(Brief.created_at.desc())
        .all()
    )
