import json

import pytest

BASELINE = "Users may cancel at any time. Personal data is retained for 30 days after account closure and is never sold."
PAGE = ("Terms of Service. Users may cancel at any time. Personal data is retained for "
        "30 days after account closure and is never sold. These terms explain account use, "
        "acceptable conduct, service availability, support, and how notices are delivered. "
        "Nothing in this page changes fees, liability, termination, or data rights.")


def deploy(direct_vm, direct_deploy, direct_alice):
    direct_vm.sender = direct_alice
    return direct_deploy("contracts/clause_sentinel.py")


def test_register_and_read_watch(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    watch_id = contract.register_watch("Example Terms", "https://example.com/terms", BASELINE)
    assert watch_id == "0"
    assert contract.get_watch_count() == "1"
    watch = json.loads(contract.get_watch(watch_id))
    assert watch["name"] == "Example Terms"
    assert watch["last_verdict"] == "unchecked"
    assert watch["checks"] == "0"


def test_register_rejects_non_https(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    with pytest.raises(Exception):
        contract.register_watch("Example Terms", "http://example.com/terms", BASELINE)


def test_check_no_material_change(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    watch_id = contract.register_watch("Example Terms", "https://example.com/terms", BASELINE)
    direct_vm.mock_web(r".*example\\.com.*", {"status": 200, "body": PAGE})
    direct_vm.mock_llm(r".*ClauseSentinel.*", json.dumps({
        "verdict": "no_material_change",
        "summary": "Cancellation and retention clauses match the baseline.",
        "evidence": "Personal data is retained for 30 days and is never sold.",
    }))
    result = json.loads(contract.check_watch(watch_id))
    assert result["verdict"] == "no_material_change"
    assert result["check_id"] == "0"
    assert contract.get_check_count() == "1"
    assert json.loads(contract.get_watch(watch_id))["checks"] == "1"


def test_check_material_change(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    watch_id = contract.register_watch("Example Terms", "https://example.com/terms", BASELINE)
    direct_vm.mock_web(r".*example\\.com.*", {"status": 200, "body": PAGE})
    direct_vm.mock_llm(r".*ClauseSentinel.*", json.dumps({
        "verdict": "material_change",
        "summary": "Retention period changed.",
        "evidence": "Data is now retained indefinitely.",
    }))
    result = json.loads(contract.check_watch(watch_id))
    assert result["verdict"] == "material_change"
    assert json.loads(contract.get_check("0"))["watch_id"] == watch_id


def test_unknown_watch_raises(direct_vm, direct_deploy, direct_alice):
    contract = deploy(direct_vm, direct_deploy, direct_alice)
    with pytest.raises(Exception):
        contract.get_watch("99")
