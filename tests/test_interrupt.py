import runpy
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from quickhost import CliResponse


class Parser:
    def add_subparsers(self, parser):
        parser.add_subparsers(dest='fake').add_parser('make')


def run_make(app):
    plugin = SimpleNamespace(name='fake', parser=Parser, app=Mock(return_value=app))
    with patch('quickhost.QuickhostPlugin.fetch_all_plugins', return_value={'fake': plugin}), \
            patch('quickhost.Cli.do_logging'), patch('sys.argv', ['quickhost', 'fake', 'make']):
        runpy.run_module('scripts.main', run_name='__main__')


def test_interrupt_while_waiting_for_hosts(capsys):
    app = Mock()
    app.create.side_effect = KeyboardInterrupt
    # pytest must not interpret the original failure as a request to stop the suite.
    try:
        with pytest.raises(SystemExit) as exc:
            run_make(app)
    except KeyboardInterrupt:
        pytest.fail('KeyboardInterrupt escaped the CLI')

    assert exc.value.code == 130
    out, err = capsys.readouterr()
    assert not out
    assert 'Interrupted' in err
    assert 'Traceback' not in err
    app.create.assert_called_once()


def test_completed_make(capsys):
    app = Mock()
    app.create.return_value = CliResponse('ready', '', 0)
    with pytest.raises(SystemExit) as exc:
        run_make(app)

    assert exc.value.code == 0
    out, err = capsys.readouterr()
    assert 'ready' in out
    assert not err
