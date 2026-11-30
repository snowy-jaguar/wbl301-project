"""Unit tests for the free-text answer parsers."""

import pytest

from app.services import extraction


@pytest.mark.parametrize(
    ("total", "expected"),
    [(0, 0), (1, 1), (5, 2), (6, 3), (20, 4), (61, 5)],
)
def test_required_sample(total, expected):
    assert extraction.required_sample(total) == expected


@pytest.mark.parametrize(
    ("line", "os_description", "quantity"),
    [
        ("2x Windows 11 Pro 24H2", "Windows 11 Pro 24H2", 2),
        (
            "15 Dell laptops running Windows 11 Business version 24H2",
            "Windows 11 Business version 24H2",
            15,
        ),
        (
            "Lenovo ThinkPad Windows 11 Enterprise 23H2 x55",
            "Windows 11 Enterprise 23H2",
            55,
        ),
        ("1 x Samsung Android 16", "Android 16", 1),
        ("Apple iOS 26", "iOS 26", 1),
    ],
)
def test_parse_device_lines_formats(line, os_description, quantity):
    [entry] = extraction.parse_device_lines(line, "desktop")
    assert entry["os_description"] == os_description
    assert entry["total_quantity"] == quantity
    assert entry["required_sample"] == extraction.required_sample(quantity)


def test_parse_device_lines_skips_hardware_and_location_noise():
    text = "UK\n9x Dell, 1x Lenovo\n3x Windows 11 Pro"
    entries = extraction.parse_device_lines(text, "desktop")
    assert [e["os_description"] for e in entries] == ["Windows 11 Pro"]


def test_parse_network_lines():
    text = "Office LAN at Plymouth for staff\nGuest Wi-Fi"
    assert extraction.parse_network_lines(text) == [
        {"network_name": "Office LAN", "location": "Plymouth"},
        {"network_name": "Guest Wi-Fi", "location": ""},
    ]


def test_parse_cloud_service_lines():
    names = [
        s["service_name"]
        for s in extraction.parse_cloud_service_lines("Microsoft 365, Xero\nSlack")
    ]
    assert names == ["Microsoft 365", "Xero", "Slack"]
