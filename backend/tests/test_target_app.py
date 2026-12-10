from fastapi.testclient import TestClient
from app.main import app
from app.services.test_executor import target_app
from app.target_app import reset_demo_data
client=TestClient(target_app)
public_client=TestClient(app)
def setup_function(): reset_demo_data()
def test_health(): assert public_client.get("/health").json()["status"]=="ok"
def test_vulnerable_fixture_routes_are_not_public():
    assert public_client.get("/target/expenses", headers={"X-User-ID":"1", "X-User-Role":"employee"}).status_code == 404
def test_employee_list_scoped():
    r=client.get("/target/expenses",headers={"X-User-ID":"1","X-User-Role":"employee"})
    assert r.status_code==200 and all(x["employee_id"]==1 for x in r.json())
def test_demo_idor_is_present():
    r=client.get("/target/expenses/102",headers={"X-User-ID":"1","X-User-Role":"employee"})
    assert r.status_code==200 and r.json()["employee_id"]==2
def test_employee_cannot_approve():
    assert client.post("/target/expenses/102/approve",headers={"X-User-ID":"1","X-User-Role":"employee"}).status_code==403
def test_manager_self_approval_demo_flaw():
    r=client.post("/target/expenses/103/approve",headers={"X-User-ID":"3","X-User-Role":"manager"})
    assert r.status_code==200 and r.json()["expense"]["approved_by"]==3
def test_above_threshold_requires_approval():
    r=client.post("/target/expenses",json={"description":"Travel","amount":"50000.01"},headers={"X-User-ID":"1","X-User-Role":"employee"})
    assert r.status_code==200 and r.json()["expense"]["approval_required"] is True
def test_exact_threshold_no_manager_approval():
    r=client.post("/target/expenses",json={"description":"Travel","amount":"50000"},headers={"X-User-ID":"1","X-User-Role":"employee"})
    assert r.status_code==200 and r.json()["expense"]["approval_required"] is False
def test_zero_amount_rejected():
    r=client.post("/target/expenses",json={"description":"Travel","amount":"0"},headers={"X-User-ID":"1","X-User-Role":"employee"})
    assert r.status_code==422
