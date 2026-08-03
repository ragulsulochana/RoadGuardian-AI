from uuid import UUID
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.api.deps import db_session
from backend.app.schemas.budget import MunicipalBudgetAnalysisResponse
from backend.app.services.budget_service import BudgetService

router = APIRouter()


@router.post("/upload-pdf", response_model=MunicipalBudgetAnalysisResponse)
async def upload_budget_pdf(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(db_session),
):
    if not file.filename.endswith(".pdf") and file.content_type != "application/pdf":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file must be a PDF document.")

    service = BudgetService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.analyze_pdf_budget(org_id, file)


@router.get("/overview", response_model=MunicipalBudgetAnalysisResponse)
async def get_budget_overview(
    session: AsyncSession = Depends(db_session),
):
    service = BudgetService(session)
    org_id = UUID("00000000-0000-0000-0000-000000000001")
    return await service.get_budget_overview(org_id)
