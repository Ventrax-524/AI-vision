from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.core.security import create_access_token
from app.core.utils import encrypt_aes, log_action
from app import models, schemas

router = APIRouter(prefix="/auth", tags=["auth"])

class LoginBody(BaseModel):
    phone: str
    code: str

@router.post("/login", response_model=schemas.Resp)
def login(body: LoginBody, db: Session = Depends(get_db)):
    if body.code != "123456":
        raise HTTPException(status_code=400, detail="验证码错误")
    openid = f"mock_openid_{body.phone}"
    user = db.query(models.User).filter(models.User.openid == openid).first()
    if not user:
        user = models.User(
            openid=openid,
            nickname=f"用户{body.phone[-4:]}",
            phone=encrypt_aes(body.phone),
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        log_action("user_register", user.id, {"phone": body.phone})
    token = create_access_token({"sub": openid})
    log_action("user_login", user.id)
    return schemas.Resp(data={"token": token, "user": schemas.UserOut.model_validate(user)})
