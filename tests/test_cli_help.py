import runpy
import sys
from pathlib import Path
from unittest.mock import Mock, patch

import pytest

from quickhost.QuickhostPlugin import Plugin


class ExampleParser:
    def add_subparsers(self, parser):
        actions = parser.add_subparsers(dest='example')
        actions.add_parser('make').add_argument('--size')


@pytest.mark.parametrize('argv, expected, excluded', [
    (['--help'], 'example', '--size'),
    (['example', '-h'], 'make', '--size'),
    (['example', 'make', '--help'], '--size', '--version'),
    (['--help', 'example', 'make'], '--version', '--size'),
    (['-h'], 'No plugins', '{}'),
])
def test_cli_help(argv, expected, excluded, monkeypatch, capsys):
    app = Mock()
    plugin = Plugin('example', 'quickhost-example', '1', app, ExampleParser)
    plugins = {} if argv == ['-h'] else {'example': plugin}
    script = Path(__file__).parents[1] / 'src' / 'scripts' / 'main.py'
    monkeypatch.setattr(sys, 'argv', ['quickhost'] + argv)
    with patch('quickhost.QuickhostPlugin.fetch_all_plugins', return_value=plugins):
        with pytest.raises(SystemExit) as exit_info:
            runpy.run_path(str(script))
    app.assert_not_called()
    assert exit_info.value.code == 0
    out, err = capsys.readouterr()
    assert expected in out
    assert excluded not in out
    assert not err
