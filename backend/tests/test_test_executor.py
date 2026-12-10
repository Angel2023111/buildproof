import asyncio
from app.schemas import ExtractedRequirement, TestIdea as Scenario
from app.services.test_executor import identify_test_template, run_template


def make_requirement(statement, idea_name, action="Submit an expense", expected="Expected behavior is enforced"):
    idea = Scenario(
        name=idea_name,
        scenario_type="boundary",
        actor="Employee",
        action=action,
        expected_result=expected,
    )
    requirement = ExtractedRequirement(
        requirement_id="REQ-006",
        statement=statement,
        category="business_rule",
        actor="Employee",
        action="Submit expense",
        resource="Expense",
        expected_behavior="Expenses greater than 50,000 require manager approval.",
        risk="medium",
        test_ideas=[idea],
    )
    return requirement, idea


def test_threshold_scenarios_map_without_numbers_in_titles():
    statement = "Expenses greater than 50,000 require manager approval."
    cases = [
        ("Expense Above Threshold Approval Requirement", "expense_above_threshold"),
        ("Expense At Threshold Approval Requirement", "expense_at_threshold"),
        ("Expense Below Threshold Approval Requirement", "expense_below_threshold"),
    ]
    for name, expected_template in cases:
        requirement, idea = make_requirement(statement, name)
        assert identify_test_template(requirement, idea) == expected_template


def test_explicit_amount_overrides_ambiguous_title():
    requirement, idea = make_requirement(
        "Expenses greater than 50,000 require manager approval.",
        "Submit boundary expense",
        action="Submit an expense of 60000",
    )
    assert identify_test_template(requirement, idea) == "expense_above_threshold"


def test_threshold_execution_uses_stable_boundary_values():
    async def run_all():
        outputs = {}
        for template in (
            "expense_above_threshold",
            "expense_at_threshold",
            "expense_below_threshold",
        ):
            _, idea = make_requirement(
                "Expenses greater than 50,000 require manager approval.",
                template,
            )
            outputs[template] = await run_template(template, idea)
        return outputs

    outputs = asyncio.run(run_all())
    assert all(result["status"] == "PASS" for result in outputs.values())
    assert outputs["expense_above_threshold"]["evidence"]["response_excerpt"]["amount"] == 60000.0
    assert outputs["expense_at_threshold"]["evidence"]["response_excerpt"]["amount"] == 50000.0
    assert outputs["expense_below_threshold"]["evidence"]["response_excerpt"]["amount"] == 40000.0
