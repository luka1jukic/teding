from datetime import date

from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app
from app.models import WorkOrderStatus


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SQLModel.metadata.create_all(test_engine)


def get_test_session():
    with Session(test_engine) as session:
        yield session


def setup_module(module):  # type: ignore
    app.dependency_overrides[get_session] = get_test_session


def teardown_module(module):  # type: ignore
    app.dependency_overrides.clear()


def test_create_flow_and_dashboard():
    client = TestClient(app)

    # Create master data
    response = client.post(
        "/clients",
        json={
            "name": "Namještaj d.o.o.",
            "contact_person": "Ana",
            "email": "ana@example.com",
        },
    )
    assert response.status_code == 201
    client_id = response.json()["id"]

    response = client.post(
        "/employees",
        json={
            "first_name": "Ivan",
            "last_name": "Ivić",
            "role": "Voditelj proizvodnje",
        },
    )
    assert response.status_code == 201
    employee_id = response.json()["id"]

    response = client.post(
        "/sales-orders",
        json={
            "code": "SO-001",
            "client_id": client_id,
            "order_date": date.today().isoformat(),
            "description": "Kuhinjski elementi",
        },
    )
    assert response.status_code == 201
    sales_order_id = response.json()["id"]

    response = client.post(
        "/work-orders",
        json={
            "code": "WO-001",
            "sales_order_id": sales_order_id,
            "assigned_employee_id": employee_id,
            "planned_start_date": date.today().isoformat(),
            "status": WorkOrderStatus.NAPRAVLJEN_RN.value,
        },
    )
    assert response.status_code == 201
    work_order = response.json()
    assert work_order["status"] == WorkOrderStatus.NAPRAVLJEN_RN.value

    # Update work order status
    response = client.patch(
        f"/work-orders/{work_order['id']}",
        json={"status": WorkOrderStatus.RADI_SE.value},
    )
    assert response.status_code == 200
    assert response.json()["status"] == WorkOrderStatus.RADI_SE.value

    # Dashboard metrics
    response = client.get("/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert data["sales_order_totals"]["New"] == 1
    assert data["work_order_totals"][WorkOrderStatus.RADI_SE.value] == 1
    assert len(data["open_work_orders"]) == 1
