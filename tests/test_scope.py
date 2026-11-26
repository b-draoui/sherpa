import pytest

from sherpa.scope import ScopeError, check_target

ALLOW = ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"]


def test_private_lab_ip_is_allowed():
    res = check_target("10.10.11.5", ALLOW, allow_public=False)
    assert res.allowed
    assert res.ip == "10.10.11.5"


def test_url_is_normalised_to_host():
    res = check_target("http://10.10.11.5:8080/admin", ALLOW, allow_public=False)
    assert res.host == "10.10.11.5"
    assert res.allowed


def test_public_ip_is_refused_by_default():
    res = check_target("8.8.8.8", ALLOW, allow_public=False)
    assert not res.allowed
    assert "public" in res.reason.lower()


def test_public_ip_allowed_only_when_opted_in():
    res = check_target("8.8.8.8", ALLOW, allow_public=True)
    assert res.allowed


def test_private_but_out_of_allowlist_is_refused():
    res = check_target("127.0.0.1", ALLOW, allow_public=False)
    assert not res.allowed


def test_loopback_allowed_if_range_added():
    res = check_target("127.0.0.1", ALLOW + ["127.0.0.0/8"], allow_public=False)
    assert res.allowed


def test_unresolvable_host_raises():
    with pytest.raises(ScopeError):
        check_target("this-host-does-not-exist.invalid", ALLOW, allow_public=False)


def test_bad_cidr_raises():
    with pytest.raises(ScopeError):
        check_target("10.10.11.5", ["not-a-cidr"], allow_public=False)
