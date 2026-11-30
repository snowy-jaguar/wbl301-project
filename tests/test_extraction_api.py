"""Smoke tests for the upload route."""


def test_upload_returns_answers_and_structured_fields(client, answer_pdf):
    response = client.post(
        "/extraction", files={"file": ("answers.pdf", answer_pdf, "application/pdf")}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["answers"]["A1.1"] == "Example Widgets Ltd"
    assert body["extracted"]["company_name"] == "Example Widgets Ltd"


def test_upload_rejects_non_pdf_filename(client):
    response = client.post(
        "/extraction", files={"file": ("answers.txt", b"hello", "text/plain")}
    )
    assert response.status_code == 422


def test_upload_rejects_unreadable_pdf(client):
    response = client.post(
        "/extraction", files={"file": ("broken.pdf", b"not a pdf", "application/pdf")}
    )
    assert response.status_code == 422


def test_upload_rejects_pdf_without_answers(client):
    import pymupdf

    doc = pymupdf.open()
    doc.new_page()
    response = client.post(
        "/extraction", files={"file": ("blank.pdf", doc.tobytes(), "application/pdf")}
    )
    assert response.status_code == 422
    assert "No CE question answers" in response.json()["detail"]
