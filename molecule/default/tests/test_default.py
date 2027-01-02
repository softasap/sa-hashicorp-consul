import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_consul_binary(host):
    f = host.file('/usr/local/bin/consul')

    assert f.exists
    assert f.user == 'root'


def test_service_running_and_enabled(host):
    assert not host.ansible(
            "service",
            "name=consul enabled=true state=started")['changed']


def test_api_listens_on_8500(host):
    assert host.socket("tcp://8500").is_listening
