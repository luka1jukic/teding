from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Optional

from sqlmodel import Field, SQLModel


class WorkOrderStatus(str, Enum):
    NAPRAVITI_RN = "Napraviti RN"
    NAPRAVLJEN_RN = "Napravljen RN"
    RADI_SE = "Radi se"
    ZAVRSEN = "Zavrsen"


class SalesOrderStatus(str, Enum):
    NEW = "New"
    IN_PROGRESS = "In progress"
    COMPLETED = "Completed"


class ClientBase(SQLModel):
    name: str
    contact_person: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class Client(ClientBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class ClientCreate(ClientBase):
    pass


class ClientRead(ClientBase):
    id: int


class ArticleBase(SQLModel):
    code: str = Field(index=True)
    name: str
    description: Optional[str] = None
    unit_price: Optional[float] = None


class Article(ArticleBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class ArticleCreate(ArticleBase):
    pass


class ArticleRead(ArticleBase):
    id: int


class EmployeeBase(SQLModel):
    first_name: str
    last_name: str
    role: Optional[str] = None
    email: Optional[str] = Field(default=None, index=True)


class Employee(EmployeeBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeRead(EmployeeBase):
    id: int


class SalesOrderBase(SQLModel):
    code: str = Field(index=True)
    client_id: int = Field(foreign_key="client.id")
    order_date: date
    due_date: Optional[date] = None
    description: Optional[str] = None
    status: SalesOrderStatus = Field(default=SalesOrderStatus.NEW)


class SalesOrder(SalesOrderBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class SalesOrderCreate(SalesOrderBase):
    pass


class SalesOrderRead(SalesOrderBase):
    id: int


class WorkOrderBase(SQLModel):
    code: str = Field(index=True)
    sales_order_id: Optional[int] = Field(default=None, foreign_key="salesorder.id")
    assigned_employee_id: Optional[int] = Field(default=None, foreign_key="employee.id")
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_start_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    status: WorkOrderStatus = Field(default=WorkOrderStatus.NAPRAVITI_RN)
    notes: Optional[str] = None


class WorkOrder(WorkOrderBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)


class WorkOrderCreate(WorkOrderBase):
    pass


class WorkOrderRead(WorkOrderBase):
    id: int


class WorkOrderUpdate(SQLModel):
    sales_order_id: Optional[int] = None
    assigned_employee_id: Optional[int] = None
    planned_start_date: Optional[date] = None
    planned_end_date: Optional[date] = None
    actual_start_date: Optional[date] = None
    actual_end_date: Optional[date] = None
    status: Optional[WorkOrderStatus] = None
    notes: Optional[str] = None


class SalesOrderUpdate(SQLModel):
    due_date: Optional[date] = None
    description: Optional[str] = None
    status: Optional[SalesOrderStatus] = None


class ClientUpdate(SQLModel):
    name: Optional[str] = None
    contact_person: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None


class ArticleUpdate(SQLModel):
    code: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    unit_price: Optional[float] = None


class EmployeeUpdate(SQLModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    role: Optional[str] = None
    email: Optional[str] = None
