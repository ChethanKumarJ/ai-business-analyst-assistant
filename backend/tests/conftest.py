import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["DEMO_MODE"] = "true"
os.environ.pop("OPENAI_API_KEY", None)
_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c

SAMPLE = {
    "project_name": "Customer Onboarding Improvement",
    "business_problem": "New customers abandon onboarding because verification is manual and slow.",
    "project_description": "Digitize onboarding with guided verification and status tracking.",
    "objectives": "Reduce onboarding time\nIncrease completion rate",
    "stakeholders": "Product Owner, Operations Lead, Compliance Officer",
    "challenges": "Manual document checks\nNo status visibility",
    "expected_outcomes": "Onboarding in one session\nFewer support tickets",
}
