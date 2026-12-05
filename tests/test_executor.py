import pytest

from ai_cli.executor import is_safe_read_only, parse_command


def test_parse_command_splits_arguments():
    assert parse_command('docker ps --format "table {{.Names}}"') == [
        "docker", "ps", "--format", "table {{.Names}}"
    ]


@pytest.mark.parametrize("command", [
    "rm -rf /",
    "sudo apt install docker.io",
    "apt install docker.io",
    "systemctl restart docker",
    "docker system prune -a",
    "find /tmp -delete",
    "cat /etc/os-release && id",
    "cat /etc/passwd | grep root",
    "echo hi > /tmp/file",
])
def test_mutating_or_shell_commands_are_not_auto_safe(command):
    assert not is_safe_read_only(command)


@pytest.mark.parametrize("command", [
    "uname -a",
    "cat /etc/os-release",
    "df -h",
    "free -h",
    "systemctl status docker",
    "docker ps",
    "docker version",
    "ip address show",
])
def test_known_read_only_commands(command):
    assert is_safe_read_only(command)


def test_multiline_command_rejected():
    with pytest.raises(ValueError):
        parse_command("id\nwhoami")


@pytest.mark.parametrize("command", [
    "pacman -S docker",
    "apk add docker",
    "rpm -i package.rpm",
    "mount /dev/sdb1 /mnt",
])
def test_package_and_mount_mutations_are_not_auto_safe(command):
    assert not is_safe_read_only(command)
