from scripts.check_secrets import scan


def test_credential_guard_reports_type_and_line_without_values():
    synthetic = "123456789:" + "x" * 35
    findings = scan("ordinary text\nBOT_TOKEN=" + synthetic)
    assert findings == [(2, "Telegram bot token")]
    assert synthetic not in repr(findings)
