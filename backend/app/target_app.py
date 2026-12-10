from copy import deepcopy
from decimal import Decimal
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/target", tags=["controlled target application"])
INITIAL = [
 {"id":101,"employee_id":1,"employee_name":"Aarav","amount":2500.0,"status":"pending","approval_required":None,"approved_by":None},
 {"id":102,"employee_id":2,"employee_name":"Diya","amount":4200.0,"status":"pending","approval_required":None,"approved_by":None},
 {"id":103,"employee_id":3,"employee_name":"Mira","amount":12000.0,"status":"pending","approval_required":None,"approved_by":None},
]
EXPENSES = deepcopy(INITIAL)
def reset_demo_data():
    EXPENSES.clear()
    EXPENSES.extend(deepcopy(INITIAL))

class ExpenseCreate(BaseModel):
    description: str = Field(min_length=3, max_length=200)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)

@router.get("/expenses")
def list_expenses(x_user_id:int=Header(...), x_user_role:str=Header(...)):
    if x_user_role == "manager": return deepcopy(EXPENSES)
    return deepcopy([e for e in EXPENSES if e["employee_id"] == x_user_id])

@router.get("/expenses/{expense_id}")
def get_expense(expense_id:int, x_user_id:int=Header(...), x_user_role:str=Header(...)):
    expense = next((e for e in EXPENSES if e["id"] == expense_id), None)
    if not expense: raise HTTPException(404, "Expense not found")
    # INTENTIONAL DEMO IDOR: ownership is not checked on this detail endpoint.
    return deepcopy(expense)

@router.post("/expenses/{expense_id}/approve")
def approve(expense_id:int, x_user_id:int=Header(...), x_user_role:str=Header(...)):
    if x_user_role != "manager": raise HTTPException(403, "Only managers can approve expenses")
    expense = next((e for e in EXPENSES if e["id"] == expense_id), None)
    if not expense: raise HTTPException(404, "Expense not found")
    if expense["status"] != "pending": raise HTTPException(409, "Expense is not pending")
    # INTENTIONAL DEMO FLAW: self-approval is not prevented.
    expense["status"]="approved"; expense["approved_by"]=x_user_id
    return {"message":"Expense approved","expense":deepcopy(expense)}

@router.post("/expenses")
def create_expense(payload:ExpenseCreate, x_user_id:int=Header(...), x_user_role:str=Header(...)):
    if x_user_role != "employee": raise HTTPException(403, "Only employees can submit expenses")
    needs = payload.amount > Decimal("50000.00")
    record={"id":max(e["id"] for e in EXPENSES)+1,"employee_id":x_user_id,"employee_name":f"Employee {x_user_id}",
            "amount":float(payload.amount),"status":"pending" if needs else "submitted",
            "approval_required":needs,"approved_by":None}
    EXPENSES.append(record)
    return {"message":"Expense submitted","expense":deepcopy(record)}
