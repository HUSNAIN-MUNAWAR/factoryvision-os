from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from factoryvision.api import app, get_db
from factoryvision.db import Base
from factoryvision.models import Finding, InferenceJob, ReviewDecision
from factoryvision.security import create_token


def test_completed_review_cannot_be_overwritten_by_stale_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)
    seed = session_factory()
    job = InferenceJob(tenant_id="review-tenant", input_uri="demo.mp4")
    seed.add(job)
    seed.flush()
    finding = Finding(
        tenant_id="review-tenant",
        job_id=job.id,
        track_id=7,
        class_name="copper",
        confidence=0.91,
        decision="reject",
        review_status="pending",
    )
    seed.add(finding)
    seed.commit()
    finding_id = finding.id
    seed.close()

    def override_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    headers = {
        "X-Tenant-ID": "review-tenant",
        "Authorization": f"Bearer {create_token('reviewer', 'review-tenant', 'reviewer')}",
    }
    try:
        with TestClient(app) as client:
            first = client.post(
                f"/findings/{finding_id}/review",
                headers=headers,
                json={"decision": "pass", "reviewer": "reviewer@example.test"},
            )
            second = client.post(
                f"/findings/{finding_id}/review",
                headers=headers,
                json={"decision": "reject", "reviewer": "stale-client@example.test"},
            )

        assert first.status_code == 200
        assert second.status_code == 409
        check = session_factory()
        try:
            saved = check.get(Finding, finding_id)
            assert saved is not None
            assert saved.review_status == "completed"
            assert saved.decision == "pass"
            assert check.query(ReviewDecision).filter_by(finding_id=finding_id).count() == 1
        finally:
            check.close()
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(engine)
        engine.dispose()
