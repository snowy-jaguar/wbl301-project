"""Extract Cyber Essentials answers from IASME/Pervade answer-report PDFs.

Ported from the SecFormatters CE+ assessment module. Answers are read from
the report's two-column tables, where the first cell starts with a question
ID such as ``A2.4`` and the second cell holds the client's answer.
"""

import re

import pymupdf

# ── Raw extraction ─────────────────────────────────────────────────────────

# Question labels start with an ID such as A2.4 or A6.2.2
QUESTION_ID_RE = re.compile(r"^(A\d+(?:\.\d+)+)\s")
_REPORT_DATE_RE = re.compile(r"Report\s+date:\s*(\d{1,2})[/\-](\d{1,2})[/\-](\d{4})")


def extract_answers(pdf_bytes: bytes) -> tuple[dict[str, str], str | None]:
    """Return ``(question_id -> answer, report_date_iso)`` from a CE answer PDF."""
    answers: dict[str, str] = {}
    report_date: str | None = None

    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        for page_num, page in enumerate(doc):
            # The report date appears as free text on the first two pages
            if page_num < 2 and report_date is None:
                m = _REPORT_DATE_RE.search(page.get_text())
                if m:
                    day, month, year = (
                        m.group(1).zfill(2),
                        m.group(2).zfill(2),
                        m.group(3),
                    )
                    report_date = f"{year}-{month}-{day}"

            for table in page.find_tables():
                for row in table.extract():
                    if not row or len(row) < 2:
                        continue
                    label = str(row[0] or "").strip()
                    answer = str(row[1] or "").strip()
                    m = QUESTION_ID_RE.match(label)
                    if m and answer:
                        answers[m.group(1)] = answer

    return answers, report_date


# ── CE+ sampling ───────────────────────────────────────────────────────────

# (min devices, max devices, devices to sample), from the CE+ sampling rules
_SAMPLING_RULES: tuple[tuple[int, int, int], ...] = (
    (1, 1, 1),
    (2, 5, 2),
    (6, 19, 3),
    (20, 60, 4),
    (61, 9999, 5),
)


def required_sample(total: int) -> int:
    """Return how many devices a CE+ audit must sample from a population."""
    for low, high, sample in _SAMPLING_RULES:
        if low <= total <= high:
            return sample
    return 0


# ── Answer parsing ─────────────────────────────────────────────────────────

# Words that mark a line as a real operating system entry, not hardware or a location
_OS_SIGNAL_RE = re.compile(
    r"windows|macos|mac\s*os|ios|ipados|android|linux|ubuntu|debian|centos|rhel|red\s*hat|chrome\s*os",
    re.IGNORECASE,
)
_OS_EXTRACT_RE = re.compile(
    r"(Windows\s+Server[^\n,;]{0,40}"
    r"|Windows\s+\d+[^\n,;]{0,50}"
    r"|mac\s*OS\s+\S+[^\n,;]{0,20}"
    r"|iOS\s+[\d.x]+"
    r"|iPadOS\s+[\d.x]+"
    r"|Android\s+[\d.x]+"
    r"|Ubuntu\s+[\d.]+[\w.]*"
    r"|RHEL\s+[\d.]+[\w.]*"
    r"|Red\s+Hat[^\n,;]{0,30})",
    re.IGNORECASE,
)


def _split_quantity(line: str) -> tuple[int | None, str]:
    """Split a device line into ``(quantity, description)``.

    Handles ``2x Windows 11``, ``15 Dell laptops ...`` and ``... x55``.
    """
    if m := re.match(r"^(\d+)\s*[xX]\s+(.+)", line):
        return int(m.group(1)), m.group(2).strip()
    if m := re.match(r"^(\d{1,4})\s+(.+)", line):
        return int(m.group(1)), m.group(2).strip()
    if m := re.search(r"\s+[xX]\s*(\d+)\s*$", line):
        return int(m.group(1)), line[: m.start()].strip()
    return None, line


def parse_device_lines(text: str, device_type: str) -> list[dict]:
    """Parse a free-text device list (A2.4 / A2.5 / A2.6) into scope entries.

    Lines with no OS signal (e.g. ``9x Dell, 1x Lenovo``) and short location
    headers (e.g. ``UK``) are skipped.
    """
    entries = []
    for raw_line in re.split(r"[\r\n]+", text):
        line = raw_line.strip()
        if len(line) <= 4 or not _OS_SIGNAL_RE.search(line):
            continue

        qty, desc = _split_quantity(line)
        os_match = _OS_EXTRACT_RE.search(desc)
        os_desc = (os_match.group(0).strip() if os_match else desc).rstrip(".,;")
        if os_desc:
            entries.append(
                {
                    "device_type": device_type,
                    "os_description": os_desc,
                    "total_quantity": qty or 1,
                    "required_sample": required_sample(qty or 1),
                }
            )
    return entries


def parse_network_lines(text: str) -> list[dict]:
    """Parse A2.7 lines such as ``Office LAN at London for staff``."""
    entries = []
    for raw_line in re.split(r"[\r\n]+", text):
        line = raw_line.strip()
        if not line:
            continue
        m = re.match(r"^(.+?)\s+at\s+(.+?)(?:\s+for\s+.+)?$", line, re.IGNORECASE)
        if m:
            entries.append(
                {"network_name": m.group(1).strip(), "location": m.group(2).strip()}
            )
        else:
            entries.append({"network_name": line, "location": ""})
    return entries


def parse_cloud_service_lines(text: str) -> list[dict]:
    """Parse the A2.9 cloud service list (comma- or line-separated)."""
    return [
        {"service_name": item.strip(), "mfa_enabled": "Pending"}
        for item in re.split(r"[\r\n,]+", text)
        if item.strip()
    ]


# ── Structured output ──────────────────────────────────────────────────────

# Question IDs that build_extraction maps to structured fields
MAPPED_QUESTION_IDS = frozenset(
    {"A1.1", "A2.2", "A2.4", "A2.5", "A2.6", "A2.7", "A2.9", "A6.2.2"}
)


def build_extraction(answers: dict[str, str], report_date: str | None) -> dict:
    """Map raw question IDs to structured assessment fields."""
    out: dict = {}

    if report_date:
        out["ce1_date"] = report_date
    if "A1.1" in answers:
        out["company_name"] = answers["A1.1"]
    if "A2.2" in answers:
        text = answers["A2.2"]
        out["scope_description"] = text
        if m := re.search(r"excluding\s+(.+)", text, re.IGNORECASE):
            out["excluded_items"] = m.group(1).rstrip(".")
    if "A2.4" in answers:
        out["device_scope"] = parse_device_lines(answers["A2.4"], "desktop")
    if "A2.5" in answers:
        out["server_scope"] = parse_device_lines(answers["A2.5"], "server")
    if "A2.6" in answers:
        out["mobile_scope"] = parse_device_lines(answers["A2.6"], "mobile")
    if "A2.7" in answers:
        out["networks"] = parse_network_lines(answers["A2.7"])
    if "A2.9" in answers:
        out["cloud_services"] = parse_cloud_service_lines(answers["A2.9"])
    if "A6.2.2" in answers:
        out["malware_method"] = answers["A6.2.2"]

    return out
