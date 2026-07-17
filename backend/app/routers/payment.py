from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal
from app.database import get_db
from app.dependencies import get_current_user
from app.core.utils import log_action
from app import models, schemas

router = APIRouter(prefix="/payment", tags=["payment"])

@router.post("/mock_recharge", response_model=schemas.Resp)
def mock_recharge(amount: Decimal, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if amount <= 0:
        raise HTTPException(status_code=400, detail="金额需大于0")
    user.balance = Decimal(str(user.balance)) + amount
    db.add(models.Transaction(
        user_id=user.id,
        amount=amount,
        type=1,
        balance_after=user.balance,
        description="模拟充值",
    ))
    db.commit()
    log_action("mock_recharge", user.id, {"amount": float(amount)})
    return schemas.Resp(data={"balance": float(user.balance)})

@router.post("/callback", response_model=schemas.Resp)
def payment_callback(body: dict, db: Session = Depends(get_db)):
    return schemas.Resp(data={"received": True})
