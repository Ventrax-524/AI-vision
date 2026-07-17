import json
import redis
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from app.database import get_db
from app.config import get_settings
from app.dependencies import get_current_user
from app.core.utils import log_action
from app import models, schemas

settings = get_settings()
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/accept/{task_id}", response_model=schemas.Resp)
def accept_task(task_id: int, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.credit_score < 60:
        raise HTTPException(status_code=403, detail="信用分不足60，无法接单")
    lock_key = f"lock:task:{task_id}"
    lock = redis_client.set(lock_key, "1", nx=True, ex=10)
    if not lock:
        raise HTTPException(status_code=409, detail="该任务已被抢单，请刷新")
    try:
        task = db.query(models.Task).filter(models.Task.id == task_id).with_for_update().first()
        if not task or task.status != 0:
            raise HTTPException(status_code=400, detail="任务不可接单")
        order = models.Order(task_id=task_id, buyer_id=user.id, status=0)
        db.add(order)
        task.status = 1
        db.commit()
        db.refresh(order)
        log_action("order_accept", user.id, {"order_id": order.id, "task_id": task_id})
        return schemas.Resp(data={"order_id": order.id})
    finally:
        redis_client.delete(lock_key)

@router.post("/cancel/{order_id}", response_model=schemas.Resp)
def cancel_order(order_id: int, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    task = order.task
    is_seller = task.seller_id == user.id
    is_buyer = order.buyer_id == user.id
    if not is_seller and not is_buyer:
        raise HTTPException(status_code=403, detail="无权操作")
    now = datetime.now(timezone.utc).astimezone()
    if order.status == 0:
        if is_seller:
            task.status = 5
            order.status = 4
            total = Decimal(str(task.amount_frozen))
            seller = task.seller
            seller.balance = Decimal(str(seller.balance)) + total
            seller.frozen_balance = Decimal(str(seller.frozen_balance)) - total
            db.add(models.Transaction(
                user_id=seller.id,
                order_id=order.id,
                amount=total,
                type=4,
                balance_after=seller.balance,
                description=f"卖家接单前取消，解冻资金 订单:{order.id}",
            ))
            db.commit()
            log_action("order_cancel_seller_pre", user.id, {"order_id": order.id})
            return schemas.Resp(data={"refund": float(total)})
        else:
            raise HTTPException(status_code=400, detail="买家暂无法取消")
    elif order.status in [1, 2]:
        penalty = Decimal(str(task.penalty))
        if is_seller:
            seller = task.seller
            reward = Decimal(str(task.reward))
            seller.balance = Decimal(str(seller.balance)) + reward
            seller.frozen_balance = Decimal(str(seller.frozen_balance)) - Decimal(str(task.amount_frozen))
            db.add(models.Transaction(
                user_id=seller.id,
                order_id=order.id,
                amount=reward,
                type=4,
                balance_after=seller.balance,
                description=f"卖家取消退回报酬 订单:{order.id}",
            ))
            buyer = order.buyer
            buyer.balance = Decimal(str(buyer.balance)) + penalty
            db.add(models.Transaction(
                user_id=buyer.id,
                order_id=order.id,
                amount=penalty,
                type=1,
                balance_after=buyer.balance,
                description=f"卖家取消赔付违约金 订单:{order.id}",
            ))
            task.status = 5
            order.status = 4
            db.commit()
            log_action("order_cancel_seller_post", user.id, {"order_id": order.id, "penalty": float(penalty)})
            return schemas.Resp(data={"penalty_paid": float(penalty)})
        else:
            buyer = order.buyer
            if Decimal(str(buyer.balance)) < penalty:
                raise HTTPException(status_code=400, detail="余额不足，无法支付违约金")
            buyer.balance = Decimal(str(buyer.balance)) - penalty
            db.add(models.Transaction(
                user_id=buyer.id,
                order_id=order.id,
                amount=penalty,
                type=2,
                balance_after=buyer.balance,
                description=f"买家取消支付违约金 订单:{order.id}",
            ))
            seller = task.seller
            seller.balance = Decimal(str(seller.balance)) + penalty
            seller.frozen_balance = Decimal(str(seller.frozen_balance)) - Decimal(str(task.amount_frozen))
            db.add(models.Transaction(
                user_id=seller.id,
                order_id=order.id,
                amount=penalty,
                type=1,
                balance_after=seller.balance,
                description=f"买家取消卖家获赔违约金 订单:{order.id}",
            ))
            total_return = Decimal(str(task.amount_frozen)) - penalty
            if total_return > 0:
                seller.balance = Decimal(str(seller.balance)) + total_return
                db.add(models.Transaction(
                    user_id=seller.id,
                    order_id=order.id,
                    amount=total_return,
                    type=4,
                    balance_after=seller.balance,
                    description=f"买家取消解冻剩余资金 订单:{order.id}",
                ))
            task.status = 5
            order.status = 4
            db.commit()
            log_action("order_cancel_buyer", user.id, {"order_id": order.id, "penalty": float(penalty)})
            return schemas.Resp(data={"penalty_paid": float(penalty)})
    else:
        raise HTTPException(status_code=400, detail="当前状态不可取消")

@router.post("/complete/{order_id}", response_model=schemas.Resp)
def complete_order(order_id: int, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order or order.buyer_id != user.id:
        raise HTTPException(status_code=403, detail="无权操作")
    if order.status not in [0, 1]:
        raise HTTPException(status_code=400, detail="当前状态不可标记完成")
    order.status = 2
    order.complete_time = datetime.now(timezone.utc).astimezone()
    order.task.status = 3
    db.commit()
    log_action("order_complete", user.id, {"order_id": order.id})
    return schemas.Resp(data={"status": 2})

@router.post("/confirm/{order_id}", response_model=schemas.Resp)
def confirm_order(order_id: int, user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order or order.task.seller_id != user.id:
        raise HTTPException(status_code=403, detail="无权操作")
    if order.status != 2:
        raise HTTPException(status_code=400, detail="当前状态不可确认")
    reward = Decimal(str(order.task.reward))
    frozen = Decimal(str(order.task.amount_frozen))
    buyer = order.buyer
    seller = order.task.seller
    buyer.balance = Decimal(str(buyer.balance)) + reward
    db.add(models.Transaction(
        user_id=buyer.id,
        order_id=order.id,
        amount=reward,
        type=1,
        balance_after=buyer.balance,
        description=f"任务完成获报酬 订单:{order.id}",
    ))
    return_to_seller = frozen - reward
    if return_to_seller > 0:
        seller.balance = Decimal(str(seller.balance)) + return_to_seller
        db.add(models.Transaction(
            user_id=seller.id,
            order_id=order.id,
            amount=return_to_seller,
            type=4,
            balance_after=seller.balance,
            description=f"任务完成解冻剩余资金 订单:{order.id}",
        ))
    seller.frozen_balance = Decimal(str(seller.frozen_balance)) - frozen
    order.status = 3
    order.confirm_time = datetime.now(timezone.utc).astimezone()
    order.task.status = 4
    db.commit()
    log_action("order_confirm", user.id, {"order_id": order.id, "reward": float(reward)})
    return schemas.Resp(data={"reward": float(reward)})

@router.get("/my", response_model=schemas.Resp)
def my_orders(
    role: str = Query(..., pattern="^(published|accepted)$"),
    user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    items = []
    if role == "published":
        tasks = db.query(models.Task).filter(models.Task.seller_id == user.id).order_by(models.Task.created_at.desc()).all()
        for t in tasks:
            out = schemas.TaskOut.model_validate(t)
            out.seller_nickname = user.nickname
            out.seller_credit_score = user.credit_score
            d = out.model_dump()
            d["order"] = schemas.OrderOut.model_validate(t.order).model_dump() if t.order else None
            items.append(d)
    else:
        orders = db.query(models.Order).filter(models.Order.buyer_id == user.id).order_by(models.Order.created_at.desc()).all()
        for o in orders:
            d = schemas.OrderOut.model_validate(o).model_dump()
            d["task"] = schemas.TaskOut.model_validate(o.task).model_dump() if o.task else None
            items.append(d)
    return schemas.Resp(data={"items": items})
