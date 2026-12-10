from collections import Counter, defaultdict
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from app.schemas import RequirementAnalysisRequest, VerifyRequest, VerifyResponse
from app.services.requirement_analyzer import analyze_requirements
from app.services.test_executor import execute_requirements

load_dotenv()
app = FastAPI(title="BuildProof API", version="1.1.0")
configured_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173"
).split(",")

allowed_origins = list({
    origin.strip().rstrip("/")
    for origin in configured_origins
    if origin.strip()
} | {
    "https://buildproof-omega.vercel.app",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
})
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# The intentionally vulnerable target router is NOT mounted on the public API.
# The test executor imports it into a private in-process ASGI app instead.


@app.get("/health")
def health():
    return {"status": "ok", "service": "buildproof-api", "version": "1.1.0"}


@app.post("/api/analyze-requirements")
async def analyze(request: RequirementAnalysisRequest):
    return await analyze_requirements(request.requirements_text)


@app.post("/api/verify", response_model=VerifyResponse)
async def verify(request: VerifyRequest):
    analysis = await analyze_requirements(request.requirements_text)
    results = await execute_requirements(analysis.requirements)
    counts = Counter(item["status"] for item in results)

    results_by_requirement = defaultdict(list)
    for item in results:
        results_by_requirement[item["requirement_id"]].append(item["status"])

    failed_ids = {
        requirement_id for requirement_id, statuses in results_by_requirement.items()
        if "FAIL" in statuses
    }
    fully_verified = 0
    partially_verified = 0
    unverified = 0
    for requirement in analysis.requirements:
        statuses = results_by_requirement.get(requirement.requirement_id, [])
        executed = [status for status in statuses if status in ("PASS", "FAIL")]
        unsupported = [status for status in statuses if status == "UNSUPPORTED"]
        if not executed:
            unverified += 1
        elif unsupported:
            partially_verified += 1
        else:
            fully_verified += 1

    coverage = {
        "total_requirements": len(analysis.requirements),
        "requirements_with_scenarios": sum(bool(v) for v in results_by_requirement.values()),
        "requirements_with_failures": len(failed_ids),
        "requirements_without_failures": len(results_by_requirement) - len(failed_ids),
        "fully_verified": fully_verified,
        "partially_verified": partially_verified,
        "unverified": unverified,
    }
    critical_fail = any(
        requirement.risk == "critical" and requirement.requirement_id in failed_ids
        for requirement in analysis.requirements
    )
    verdict = (
        "BLOCKED" if counts["FAIL"] or critical_fail
        else "READY WITH WARNINGS" if counts["UNSUPPORTED"]
        else "READY"
    )
    return VerifyResponse(
        requirements=analysis.requirements,
        assumptions=analysis.assumptions,
        clarification_questions=analysis.clarification_questions,
        total=len(results),
        passed=counts["PASS"],
        failed=counts["FAIL"],
        unsupported=counts["UNSUPPORTED"],
        requirement_coverage=coverage,
        verdict=verdict,
        results=results,
    )
