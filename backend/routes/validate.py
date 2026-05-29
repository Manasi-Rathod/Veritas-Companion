from fastapi import APIRouter
from schemas import ReferenceValidationResponse
from utils.bible_reference import validate_bible_reference

router = APIRouter(prefix="/validate", tags=["validation"])


@router.get("/bible-reference", response_model=ReferenceValidationResponse)
def validate_reference(reference: str) -> ReferenceValidationResponse:
    return ReferenceValidationResponse(**validate_bible_reference(reference))
