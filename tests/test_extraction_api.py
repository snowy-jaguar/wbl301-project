"""Smoke tests for the upload route."""


def test_upload_returns_answers_and_structured_fields(client, answer_pdf):
    response = client.post(
        "/extraction", files={"file": ("answers.pdf", answer_pdf, "application/pdf")}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["answers"]["A1.1"] == "Example Widgets Ltd"
    assert body["extracted"]["company_name"] == "Example Widgets Ltd"
