from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, JSON, SmallInteger, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.database import Base
from app.core.utils import now_shanghai

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    openid = Column(String(64), unique=True, nullable=False, comment="微信openid")
    nickname = Column(String(64), nullable=True, comment="昵称")
    avatar = Column(String(255), nullable=True, comment="头像")
    phone = Column(String(128), nullable=True, comment="手机号(加密)")
    real_name = Column(String(128), nullable=True, comment="真实姓名(加密)")
    id_card = Column(String(256), nullable=True, comment="身份证号(加密)")
    credit_score = Column(Integer, default=100, comment="信用分")
    role_type = Column(SmallInteger, default=3, comment="1社恐卖家 2社牛买家 3双角色")
    is_certified = Column(SmallInteger, default=0, comment="0未认证 1已认证")
    balance = Column(DECIMAL(12, 2), default=0, comment="余额(元)")
    frozen_balance = Column(DECIMAL(12, 2), default=0, comment="冻结金额(元)")
    created_at = Column(DateTime, default=now_shanghai, comment="创建时间")
    updated_at = Column(DateTime, default=now_shanghai, onupdate=now_shanghai, comment="更新时间")

    tasks = relationship("Task", back_populates="seller")
    orders = relationship("Order", foreign_keys="Order.buyer_id", back_populates="buyer")
    transactions = relationship("Transaction", back_populates="user")

class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="发布者")
    title = Column(String(128), nullable=False, comment="标题")
    description = Column(Text, nullable=True, comment="描述")
    category = Column(String(32), nullable=False, comment="砍价/陪同/谈判/排队/其他")
    address = Column(String(255), nullable=True, comment="详细地址")
    lat_lng = Column(String(64), nullable=True, comment="经纬度")
    meet_time = Column(DateTime, nullable=False, comment="约定时间")
    estimated_duration = Column(Integer, default=60, comment="预计耗时(分钟)")
    reward = Column(DECIMAL(10, 2), nullable=False, comment="报酬(元)")
    penalty = Column(DECIMAL(10, 2), nullable=False, comment="违约金(元)")
    status = Column(SmallInteger, default=0, comment="0待接单 1已接单 2执行中 3待确认 4已完成 5已取消 6争议中")
    amount_frozen = Column(DECIMAL(12, 2), default=0, comment="托管冻结金额(元)")
    created_at = Column(DateTime, default=now_shanghai, comment="创建时间")
    updated_at = Column(DateTime, default=now_shanghai, onupdate=now_shanghai, comment="更新时间")

    seller = relationship("User", back_populates="tasks")
    order = relationship("Order", uselist=False, back_populates="task")

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), unique=True, nullable=False, comment="任务")
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="接单者")
    status = Column(SmallInteger, default=0, comment="0待履约 1履约中 2待确认 3已完成 4已取消")
    accept_time = Column(DateTime, default=now_shanghai, comment="接单时间")
    complete_time = Column(DateTime, nullable=True, comment="完成点击时间")
    confirm_time = Column(DateTime, nullable=True, comment="卖家确认时间")
    created_at = Column(DateTime, default=now_shanghai, comment="创建时间")
    updated_at = Column(DateTime, default=now_shanghai, onupdate=now_shanghai, comment="更新时间")

    task = relationship("Task", back_populates="order")
    buyer = relationship("User", foreign_keys=[buyer_id], back_populates="orders")
    transactions = relationship("Transaction", back_populates="order")
    disputes = relationship("Dispute", back_populates="order")

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户")
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True, comment="订单")
    amount = Column(DECIMAL(10, 2), nullable=False, comment="金额(元)")
    type = Column(SmallInteger, nullable=False, comment="1入账 2出账 3冻结 4解冻")
    balance_after = Column(DECIMAL(12, 2), nullable=False, comment="操作后余额(元)")
    description = Column(String(255), nullable=True, comment="说明")
    created_at = Column(DateTime, default=now_shanghai, comment="创建时间")

    user = relationship("User", back_populates="transactions")
    order = relationship("Order", back_populates="transactions")

class Dispute(Base):
    __tablename__ = "disputes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, comment="订单")
    initiator_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="发起者")
    reason = Column(Text, nullable=False, comment="争议原因")
    proof_images = Column(JSON, nullable=True, comment="证据图片URL数组")
    status = Column(SmallInteger, default=0, comment="0待仲裁 1已裁决")
    result = Column(String(255), nullable=True, comment="仲裁结果说明")
    created_at = Column(DateTime, default=now_shanghai, comment="创建时间")
    resolved_at = Column(DateTime, nullable=True, comment="裁决时间")

    order = relationship("Order", back_populates="disputes")
