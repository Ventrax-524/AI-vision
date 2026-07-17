import logging
from decimal import Decimal
from datetime import datetime, timedelta, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.database import SessionLocal
from app import models
from app.core.utils import log_action

logger = logging.getLogger("apscheduler")
scheduler = BackgroundScheduler(timezone="Asia/Shanghai")

def auto_expire_tasks():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc).astimezone()
        cutoff = now - timedelta(hours=1)
        tasks = db.query(models.Task).filter(
            models.Task.status == 0,
            models.Task.meet_time < cutoff
        ).all()
        for task in tasks:
            task.status = 5
            seller = task.seller
            total = Decimal(str(task.amount_frozen))
            seller.balance = Decimal(str(seller.balance)) + total
            seller.frozen_balance = Decimal(str(seller.frozen_balance)) - total
            db.add(models.Transaction(
                user_id=seller.id,
                amount=total,
                type=4,
                balance_after=seller.balance,
                description=f"任务过期自动下架退款 任务:{task.id}",
            ))
            logger.info(f"Auto expired task {task.id}")
        db.commit()
    except Exception as e:
        logger.error(f"auto_expire_tasks error: {e}")
        db.rollback()
    finally:
        db.close()

def auto_confirm_orders():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc).astimezone()
        cutoff = now - timedelta(hours=48)
        orders = db.query(models.Order).filter(
            models.Order.status == 2,
            models.Order.complete_time < cutoff
        ).all()
        for order in orders:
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
                description=f"超时自动确认获报酬 订单:{order.id}",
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
                    description=f"超时自动确认解冻剩余资金 订单:{order.id}",
                ))
            seller.frozen_balance = Decimal(str(seller.frozen_balance)) - frozen
            order.status = 3
            order.task.status = 4
            order.confirm_time = now
            logger.info(f"Auto confirmed order {order.id}")
            log_action("auto_confirm", None, {"order_id": order.id})
        db.commit()
    except Exception as e:
        logger.error(f"auto_confirm_orders error: {e}")
        db.rollback()
    finally:
        db.close()

def start_scheduler():
    scheduler.add_job(auto_expire_tasks, "interval", minutes=1, id="auto_expire_tasks")
    scheduler.add_job(auto_confirm_orders, CronTrigger(hour=3, minute=0), id="auto_confirm_orders")
    scheduler.start()
    logger.info("Scheduler started")

def stop_scheduler():
    scheduler.shutdown()
    logger.info("Scheduler stopped")
