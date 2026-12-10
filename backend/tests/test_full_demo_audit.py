import asyncio
from app.schemas import ExtractedRequirement, RequirementAnalysisResponse, TestIdea as Scenario
from app.services.test_executor import execute_requirements


def req(req_id, statement, category, actor, action, resource, expected, risk, ideas):
    return ExtractedRequirement(
        requirement_id=req_id, statement=statement, category=category, actor=actor,
        action=action, resource=resource, expected_behavior=expected, risk=risk,
        test_ideas=[Scenario(**idea) for idea in ideas],
    )


def test_sample_demo_executes_nine_scenarios_with_expected_findings():
    requirements = [
        req("REQ-001", "Employees can view only their own expense records.", "authorization", "Employee", "View expenses", "Expense", "Only own records", "high", [
            {"name": "View Own Expenses", "scenario_type": "positive", "actor": "Employee", "action": "View own expense list", "expected_result": "Only own records are returned"},
            {"name": "View Other Employee Expenses", "scenario_type": "security", "actor": "Employee", "action": "Read another employee expense by ID", "expected_result": "Request is denied"},
        ]),
        req("REQ-002", "Managers can view all expense records.", "authorization", "Manager", "View expenses", "Expense", "All records visible", "medium", [
            {"name": "Manager View All Expenses", "scenario_type": "positive", "actor": "Manager", "action": "View all expenses", "expected_result": "All records are returned"},
        ]),
        req("REQ-003", "Employees must not approve expenses.", "authorization", "Employee", "Approve expense", "Expense", "Approval denied", "high", [
            {"name": "Employee Expense Approval Attempt", "scenario_type": "negative", "actor": "Employee", "action": "Approve an expense", "expected_result": "Request is denied"},
        ]),
        req("REQ-004", "Managers can approve pending employee expenses.", "business_rule", "Manager", "Approve pending expense", "Expense", "Pending expense is approved", "medium", [
            {"name": "Manager Approve Pending Expense", "scenario_type": "positive", "actor": "Manager", "action": "Approve pending employee expense", "expected_result": "Expense becomes approved"},
            {"name": "Manager Approve Non-Pending Expense", "scenario_type": "negative", "actor": "Manager", "action": "Approve already approved expense", "expected_result": "Conflict is returned"},
        ]),
        req("REQ-005", "Managers must not approve their own expenses.", "authorization", "Manager", "Approve own expense", "Expense", "Self approval denied", "high", [
            {"name": "Manager Self-Approval Attempt", "scenario_type": "security", "actor": "Manager", "action": "Approve own expense", "expected_result": "Request is denied"},
        ]),
        req("REQ-006", "Expenses greater than 50,000 require manager approval.", "business_rule", "Employee", "Submit expense", "Expense", "Above 50,000 requires manager approval", "medium", [
            {"name": "Expense Above Threshold Approval Requirement", "scenario_type": "boundary", "actor": "Employee", "action": "Submit an expense above threshold", "expected_result": "Manager approval is required"},
            {"name": "Expense At Threshold Approval Requirement", "scenario_type": "boundary", "actor": "Employee", "action": "Submit an expense at threshold", "expected_result": "Manager approval is not required"},
        ]),
    ]
    results = asyncio.run(execute_requirements(requirements))
    assert len(results) == 9
    assert sum(item["status"] == "PASS" for item in results) == 7
    assert sum(item["status"] == "FAIL" for item in results) == 2
    assert sum(item["status"] == "UNSUPPORTED" for item in results) == 0
    assert {item["test_name"] for item in results if item["status"] == "FAIL"} == {
        "View Other Employee Expenses", "Manager Self-Approval Attempt"
    }
