from click.testing import CliRunner
from aegis_dualis.cli import main, scan, map

def test_main_help():
    runner = CliRunner()
    result = runner.invoke(main, ['--help'])
    assert result.exit_code == 0
    assert 'Aegis-Dualis' in result.output

def test_scan_command():
    runner = CliRunner()
    result = runner.invoke(scan)
    assert result.exit_code == 0
    assert 'Scanning for RF signatures...' in result.output

def test_map_command():
    runner = CliRunner()
    result = runner.invoke(map)
    assert result.exit_code == 0
    assert 'Generating GEOINT map to map.html...' in result.output
