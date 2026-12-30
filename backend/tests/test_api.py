from conftest import SAMPLE

def test_health_demo_mode(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok" and body["demo_mode"] is True

def test_seed_sample_project_exists(client):
    projects = client.get("/api/projects").json()
    assert any(p["is_sample"] for p in projects)

def test_generate_brd(client):
    r = client.post("/api/generate/brd", json=SAMPLE)
    assert r.status_code == 201
    doc = r.json()
    assert doc["demo_mode"] is True and doc["doc_type"] == "brd"
    content = doc["content"]
    for key in ("project_scope", "business_objectives", "functional_requirements",
                "non_functional_requirements", "business_rules", "assumptions",
                "constraints", "dependencies", "risks", "open_questions",
                "user_provided_facts"):
        assert key in content, key
    assert "manual and slow" in str(content["user_provided_facts"])

def test_generate_brd_validation(client):
    r = client.post("/api/generate/brd", json={"project_name": "Empty Project"})
    assert r.status_code == 422

def test_generate_user_stories(client):
    r = client.post("/api/generate/user-stories", json=SAMPLE)
    assert r.status_code == 201
    stories = r.json()["content"]["stories"]
    assert len(stories) >= 3
    first = stories[0]
    assert first["description"].startswith("As a ")
    assert "so that" in first["description"]
    assert "estimate" in first["story_points_note"].lower()
    assert first["acceptance_criteria"]

def test_generate_functional_requirements(client):
    r = client.post("/api/generate/functional-requirements", json=SAMPLE)
    assert r.status_code == 201
    reqs = r.json()["content"]["requirements"]
    assert reqs and reqs[0]["id"].startswith("FR-")
    assert reqs[0]["source_stakeholder"] == "Product Owner"

def test_generate_acceptance_criteria(client):
    r = client.post("/api/generate/acceptance-criteria",
                    json={"project_name": "Payments", "feature": "online payment"})
    assert r.status_code == 201
    crit = r.json()["content"]["criteria"][0]
    assert crit["statement"].startswith("Given ")
    assert ", when " in crit["statement"] and ", then " in crit["statement"]

def test_generate_process_docs(client):
    r = client.post("/api/generate/process-docs", json={
        "project_name": "Claims Intake",
        "current_process": "Email received\nManual re-keying\nApproval by email"})
    assert r.status_code == 201
    content = r.json()["content"]
    assert content["mermaid_flowchart"].startswith("flowchart TD")
    assert content["gap_analysis"] and content["as_is_process"] and content["to_be_process"]

def test_document_crud(client):
    doc = client.post("/api/generate/brd", json=SAMPLE).json()
    updated = client.put(f"/api/documents/{doc['id']}",
                         json={"status": "approved", "content_markdown": "# Edited"}).json()
    assert updated["status"] == "approved" and updated["content_markdown"] == "# Edited"
    bad = client.put(f"/api/documents/{doc['id']}", json={"status": "signed-off"})
    assert bad.status_code == 422
    assert client.delete(f"/api/documents/{doc['id']}").status_code == 204
    assert client.get(f"/api/documents/{doc['id']}").status_code == 404

def test_dashboard_counts(client):
    client.post("/api/generate/user-stories", json=SAMPLE)
    data = client.get("/api/dashboard").json()
    assert data["total_documents"] >= 1 and data["brds_created"] >= 1
    assert data["user_stories_generated"] >= 3
    assert data["recent_projects"] and "pending_review" in data
    assert len(data["generation_activity"]) == 14
    assert data["generation_activity"][-1]["count"] >= 1
    assert any(d["status"] == "pending_review" for d in data["documents_by_status"])

def test_project_crud(client):
    created = client.post("/api/projects", json={"name": "Test Project", "description": "x"})
    assert created.status_code == 201
    pid = created.json()["id"]
    assert client.get(f"/api/projects/{pid}").json()["name"] == "Test Project"
    assert client.delete(f"/api/projects/{pid}").status_code == 204
    assert client.post("/api/projects", json={"name": "x"}).status_code == 422
