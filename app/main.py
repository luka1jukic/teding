from contextlib import asynccontextmanager
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select

from .database import get_session, init_db
from .models import (
    Article,
    ArticleCreate,
    ArticleRead,
    ArticleUpdate,
    Client,
    ClientCreate,
    ClientRead,
    ClientUpdate,
    Employee,
    EmployeeCreate,
    EmployeeRead,
    EmployeeUpdate,
    SalesOrder,
    SalesOrderCreate,
    SalesOrderRead,
    SalesOrderStatus,
    SalesOrderUpdate,
    WorkOrder,
    WorkOrderCreate,
    WorkOrderRead,
    WorkOrderStatus,
    WorkOrderUpdate,
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Teding Order Management Prototype", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Client endpoints
@app.post("/clients", response_model=ClientRead, status_code=201)
def create_client(
    payload: ClientCreate, session: Session = Depends(get_session)
) -> Client:
    client = Client.model_validate(payload.model_dump())
    session.add(client)
    session.commit()
    session.refresh(client)
    return client


@app.get("/clients", response_model=List[ClientRead])
def list_clients(session: Session = Depends(get_session)) -> List[Client]:
    return session.exec(select(Client).order_by(Client.name)).all()


@app.get("/clients/{client_id}", response_model=ClientRead)
def get_client(client_id: int, session: Session = Depends(get_session)) -> Client:
    client = session.get(Client, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    return client


@app.patch("/clients/{client_id}", response_model=ClientRead)
def update_client(
    client_id: int, payload: ClientUpdate, session: Session = Depends(get_session)
) -> Client:
    client = session.get(Client, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")

    payload_data = payload.model_dump(exclude_unset=True)
    for key, value in payload_data.items():
        setattr(client, key, value)
    session.add(client)
    session.commit()
    session.refresh(client)
    return client


@app.delete("/clients/{client_id}", status_code=204)
def delete_client(client_id: int, session: Session = Depends(get_session)) -> None:
    client = session.get(Client, client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    session.delete(client)
    session.commit()


# Article endpoints
@app.post("/articles", response_model=ArticleRead, status_code=201)
def create_article(
    payload: ArticleCreate, session: Session = Depends(get_session)
) -> Article:
    article = Article.model_validate(payload.model_dump())
    session.add(article)
    session.commit()
    session.refresh(article)
    return article


@app.get("/articles", response_model=List[ArticleRead])
def list_articles(session: Session = Depends(get_session)) -> List[Article]:
    return session.exec(select(Article).order_by(Article.name)).all()


@app.patch("/articles/{article_id}", response_model=ArticleRead)
def update_article(
    article_id: int, payload: ArticleUpdate, session: Session = Depends(get_session)
) -> Article:
    article = session.get(Article, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    payload_data = payload.model_dump(exclude_unset=True)
    for key, value in payload_data.items():
        setattr(article, key, value)
    session.add(article)
    session.commit()
    session.refresh(article)
    return article


# Employee endpoints
@app.post("/employees", response_model=EmployeeRead, status_code=201)
def create_employee(
    payload: EmployeeCreate, session: Session = Depends(get_session)
) -> Employee:
    employee = Employee.model_validate(payload.model_dump())
    session.add(employee)
    session.commit()
    session.refresh(employee)
    return employee


@app.get("/employees", response_model=List[EmployeeRead])
def list_employees(session: Session = Depends(get_session)) -> List[Employee]:
    return session.exec(select(Employee).order_by(Employee.last_name)).all()


# Sales order endpoints
@app.post("/sales-orders", response_model=SalesOrderRead, status_code=201)
def create_sales_order(
    payload: SalesOrderCreate, session: Session = Depends(get_session)
) -> SalesOrder:
    if not session.get(Client, payload.client_id):
        raise HTTPException(status_code=400, detail="Client not found")
    sales_order = SalesOrder.model_validate(payload.model_dump())
    session.add(sales_order)
    session.commit()
    session.refresh(sales_order)
    return sales_order


@app.get("/sales-orders", response_model=List[SalesOrderRead])
def list_sales_orders(
    status: Optional[SalesOrderStatus] = Query(default=None),
    session: Session = Depends(get_session),
) -> List[SalesOrder]:
    query = select(SalesOrder).order_by(SalesOrder.order_date.desc())
    if status:
        query = query.where(SalesOrder.status == status)
    return session.exec(query).all()


@app.patch("/sales-orders/{sales_order_id}", response_model=SalesOrderRead)
def update_sales_order(
    sales_order_id: int,
    payload: SalesOrderUpdate,
    session: Session = Depends(get_session),
) -> SalesOrder:
    sales_order = session.get(SalesOrder, sales_order_id)
    if not sales_order:
        raise HTTPException(status_code=404, detail="Sales order not found")

    payload_data = payload.model_dump(exclude_unset=True)
    for key, value in payload_data.items():
        setattr(sales_order, key, value)

    session.add(sales_order)
    session.commit()
    session.refresh(sales_order)
    return sales_order


# Work order endpoints
@app.post("/work-orders", response_model=WorkOrderRead, status_code=201)
def create_work_order(
    payload: WorkOrderCreate, session: Session = Depends(get_session)
) -> WorkOrder:
    if payload.sales_order_id and not session.get(SalesOrder, payload.sales_order_id):
        raise HTTPException(status_code=400, detail="Sales order not found")
    if payload.assigned_employee_id and not session.get(
        Employee, payload.assigned_employee_id
    ):
        raise HTTPException(status_code=400, detail="Employee not found")

    work_order = WorkOrder.model_validate(payload.model_dump())
    session.add(work_order)
    session.commit()
    session.refresh(work_order)
    return work_order


@app.get("/work-orders", response_model=List[WorkOrderRead])
def list_work_orders(
    status: Optional[WorkOrderStatus] = Query(default=None),
    session: Session = Depends(get_session),
) -> List[WorkOrder]:
    query = select(WorkOrder).order_by(WorkOrder.planned_start_date)
    if status:
        query = query.where(WorkOrder.status == status)
    return session.exec(query).all()


@app.get("/work-orders/{work_order_id}", response_model=WorkOrderRead)
def get_work_order(
    work_order_id: int, session: Session = Depends(get_session)
) -> WorkOrder:
    work_order = session.get(WorkOrder, work_order_id)
    if not work_order:
        raise HTTPException(status_code=404, detail="Work order not found")
    return work_order


@app.patch("/work-orders/{work_order_id}", response_model=WorkOrderRead)
def update_work_order(
    work_order_id: int,
    payload: WorkOrderUpdate,
    session: Session = Depends(get_session),
) -> WorkOrder:
    work_order = session.get(WorkOrder, work_order_id)
    if not work_order:
        raise HTTPException(status_code=404, detail="Work order not found")

    payload_data = payload.model_dump(exclude_unset=True)
    if "assigned_employee_id" in payload_data and payload_data["assigned_employee_id"]:
        if not session.get(Employee, payload_data["assigned_employee_id"]):
            raise HTTPException(status_code=400, detail="Employee not found")
    if "sales_order_id" in payload_data and payload_data["sales_order_id"]:
        if not session.get(SalesOrder, payload_data["sales_order_id"]):
            raise HTTPException(status_code=400, detail="Sales order not found")

    for key, value in payload_data.items():
        setattr(work_order, key, value)

    session.add(work_order)
    session.commit()
    session.refresh(work_order)
    return work_order


@app.get("/dashboard")
def dashboard(session: Session = Depends(get_session)) -> Dict[str, object]:
    response: Dict[str, object] = {
        "sales_order_totals": {status.value: 0 for status in SalesOrderStatus},
        "work_order_totals": {status.value: 0 for status in WorkOrderStatus},
    }

    sales_order_counts = session.exec(
        select(SalesOrder.status, SalesOrder.id)
    ).all()
    for status, _ in sales_order_counts:
        response["sales_order_totals"][status.value] += 1

    work_order_counts = session.exec(select(WorkOrder.status, WorkOrder.id)).all()
    for status, _ in work_order_counts:
        response["work_order_totals"][status.value] += 1

    open_work_orders = session.exec(
        select(WorkOrder).where(WorkOrder.status != WorkOrderStatus.ZAVRSEN)
    ).all()

    response["open_work_orders"] = [
        WorkOrderRead.model_validate(order, from_attributes=True)
        for order in open_work_orders
    ]
    return response
