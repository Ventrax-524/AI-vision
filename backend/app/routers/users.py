from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_user
from app.core.utils import mask_phone, mask_name, decrypt_aes, encrypt_aes, log_action
from app import models, schemas

router = APIRouter(prefix="/user", tags=["user"])

@router.get("/profile", response_model=schemas.Resp)
def get_profile(user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    phone = decrypt_aes(user.phone) if user.phone else None
    real_name = decrypt_aes(user.real_name) if user.real_name else None
    data = schemas.UserProfile.model_validate(user)
    data.phone_masked = mask_phone(phone) if phone else None
    data.real_name_masked = mask_name(real_name) if real_name else None
    return schemas.Resp(data=data.model_dump())

@router.post("/certify", response_model=schemas.Resp)
def certify(req: schemas.CertifyReq, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.real_name = encrypt_aes(req.real_name)
    user.id_card = encrypt_aes(req.id_card)
    user.is_certified = 1
    db.commit()
    log_action("user_certify", user.id)
    return schemas.Resp(data={"is_certified": 1})
