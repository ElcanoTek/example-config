"""The bytes outbox.build_message hands SES keep every header SES must parse."""

from __future__ import annotations

from datetime import UTC, datetime
from email import policy
from email.parser import BytesParser

import outbox
import pytest

_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _build(content_type: str, filename: str) -> bytes:
    return outbox.build_message(
        sender="Victoria <victoria@example.com>",
        to=["client@example.com"],
        cc=[],
        reply_to="",
        subject="Daily summary",
        body="See attached.",
        content_type="text/plain",
        attachments=[
            {
                "RawContent": b"PK\x03\x04 not really a workbook",
                "FileName": filename,
                "ContentType": content_type,
                "ContentDisposition": "ATTACHMENT",
            }
        ],
        sent_at=datetime(2026, 12, 27, 14, 9, tzinfo=UTC),
    )


@pytest.mark.parametrize(
    ("content_type", "filename"),
    [
        (_XLSX, "Daily_Summary_2026-12-27.xlsx"),
        (_DOCX, "Quarterly_Review.docx"),
    ],
)
def test_long_attachment_content_type_stays_plain(content_type: str, filename: str) -> None:
    raw = _build(content_type, filename)

    # SES reads the raw header: an RFC 2047 encoded word inside the type
    # ("application/=?utf-8?q?vnd=2E...?=") is rejected with
    # "expected MIME subtype, got =".
    assert f"Content-Type: {content_type}".encode() in raw
    assert b"=?" not in raw

    parsed = BytesParser(policy=policy.default).parsebytes(raw)
    (part,) = list(parsed.iter_attachments())
    assert part.get_content_type() == content_type
    assert part.get_filename() == filename


def test_every_line_fits_smtp_hard_limit() -> None:
    raw = _build(_XLSX, "x" * 200 + ".xlsx")

    assert max(len(line) for line in raw.split(b"\r\n")) <= 998
