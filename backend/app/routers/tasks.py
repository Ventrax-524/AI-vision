from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from decimal import Decimal
from app.database import get_db
from app.dependencies import get_current_user
from app.core.utils import log_action
from app import models, schemas

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/publish", response_model=schemas.Resp)
def publish_task(req: schemas.TaskCreate, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.is_certified != 1:
        raise HTTPException(status_code=403, detail="请先完成实名认证")
    total = req.reward + req.penalty
    if Decimal(str(user.balance)) < total:
        raise HTTPException(status_code=400, detail="余额不足，请先充值")
    task = models.Task(
        seller_id=user.id,
        title=req.title,
        description=req.description,
        category=req.category,
        address=req.address,
        lat_lng=req.lat_lng,
        meet_time=req.meet_time,
        estimated_duration=req.estimated_duration,
        reward=req.reward,
        penalty=req.penalty,
        amount_frozen=total,
    )
    db.add(task)
    db.flush()
    user.balance = Decimal(str(user.balance)) - total
    user.frozen_balance = Decimal(str(user.frozen_balance)) + total
    tx = models.Transaction(
        user_id=user.id,
        amount=total,
        type=3,
        balance_after=user.balance,
        description=f"发布任务冻结资金 任务ID:{task.id}",
    )
    db.add(tx)
    db.commit()
    db.refresh(task)
    log_action("task_publish", user.id, {"task_id": task.id, "amount": float(total)})
    return schemas.Resp(data={"task_id": task.id})

@router.get("/list", response_model=schemas.Resp)
def list_tasks(
    category: str | None = Query(None),
    lat: float | None = Query(None),
    lng: float | None = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    q = db.query(models.Task).filter(models.Task.status == 0)
    if category:
        q = q.filter(models.Task.category == category)
    total = q.count()
    tasks = q.order_by(models.Task.created_at.desc()).offset((page - 1) * size).limit(size).all()
    items = []
    for t in tasks:
        out = schemas.TaskOut.model_validate(t)
        out.seller_nickname = t.seller.nickname if t.seller else None
        out.seller_credit_score = t.seller.credit_score if t.seller else None
        if lat and lng and t.lat_lng:
            try:
                tlat, tlng = map(float, t.lat_lng.split(","))
                dist = ((tlat - lat) ** 2 + (tlng - lng) ** 2) ** 0.5 * 111
                out.distance_text = f"{dist:.1f}km"
            except Exception:
                out.distance_text = None
        items.append(out.model_dump())
    return schemas.Resp(data={"items": items, "total": total, "page": page, "size": size})

@router.get("/{task_id}", response_model=schemas.Resp)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    out = schemas.TaskDetail.model_validate(task)
    out.seller_nickname = task.seller.nickname if task.seller else None
    out.seller_credit_score = task.seller.credit_score if task.seller else None
    return schemas.Resp(data=out.model_dump())
