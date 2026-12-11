"""Smoke tests for the inspection route."""


def test_inspection_returns_redacted_structure(client, answer_pdf):
    response = client.post(
        "/inspection", files={"file": ("client.pdf", answer_pdf, "application/pdf")}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["question_ids"] == ["A1.1", "A2.4", "A2.7", "A2.9", "A5.1"]
    assert "Example Widgets" not in response.text


def test_inspection_rejects_unreadable_pdf(client):
    response = client.post(
        "/inspection", files={"file": ("broken.pdf", b"not a pdf", "application/pdf")}
    )
    assert response.status_code == 422
