import json, os, re, httpx
from fastapi import HTTPException
from app.schemas import ExtractedRequirement, RequirementAnalysisResponse

def parse_json(text):
    text=text.strip()
    text=re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.I)
    try: return json.loads(text)
    except json.JSONDecodeError:
        a,b=text.find("{"),text.rfind("}")
        if a>=0 and b>a: return json.loads(text[a:b+1])
        raise

async def analyze_requirements(requirements_text):
    key=os.getenv("GEMINI_API_KEY")
    if not key: raise HTTPException(503,"GEMINI_API_KEY is not configured. Add it to backend/.env and restart the API.")
    model=os.getenv("GEMINI_MODEL","gemini-3.5-flash-lite")
    prompt = (
      "Act as a QA/security analyst. Break the requirements into atomic, testable requirements. "
      "Return only JSON with keys requirements, assumptions, clarification_questions. Each requirement "
      "must have requirement_id REQ-001 sequentially, statement, category (functional/authorization/"
      "validation/data_integrity/security/business_rule), actor, action, resource, expected_behavior, "
      "risk (low/medium/high/critical), test_ideas (1-5 items with name, scenario_type "
      "(positive/negative/boundary/security), actor, action, expected_result). "
      "Do not invent APIs or claim UI has been tested. Put numeric boundary values in the action. "
      "Requirements:\n" + requirements_text
    )
    url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    try:
        async with httpx.AsyncClient(timeout=float(os.getenv("GEMINI_TIMEOUT_SECONDS","45"))) as client:
            r=await client.post(url,params={"key":key},json={"contents":[{"parts":[{"text":prompt}]}],
                "generationConfig":{"temperature":0.1,"responseMimeType":"application/json"}})
            r.raise_for_status()
        raw=r.json()["candidates"][0]["content"]["parts"][0]["text"]
        data=parse_json(raw)
        reqs=[ExtractedRequirement.model_validate(x) for x in data.get("requirements",[])]
        if not reqs: raise ValueError("No requirements returned")
        return RequirementAnalysisResponse(requirements=reqs,assumptions=data.get("assumptions",[]),
            clarification_questions=data.get("clarification_questions",[]))
    except httpx.TimeoutException: raise HTTPException(504,"Gemini request timed out. Try again.")
    except httpx.HTTPStatusError as e:
        try: detail=e.response.json().get("error",{}).get("message","Gemini API request failed.")
        except Exception: detail="Gemini API request failed."
        raise HTTPException(502,detail)
    except (KeyError,IndexError,ValueError,TypeError) as e: raise HTTPException(502,f"Could not parse Gemini response: {e}")
