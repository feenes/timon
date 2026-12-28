"""Host tags survive configuration compilation and reach HTTP frontends."""
import json
from types import SimpleNamespace

import pytest
import yaml

from timon.configure import ConfigError
from timon.configure import apply_config
from timon.plugins.http_server.views import app
from timon.plugins.http_server.views import URL_PREFIX
from timon.tests.helpers import Options


def compile_hosts(tmp_path, hosts):
    config = {
        'hosts': hosts,
        'probes': {},
        'schedules': {},
        'default_params': {},
    }
    (tmp_path / 'timon.yaml').write_text(yaml.safe_dump(config))
    apply_config(Options('timon.yaml', workdir=str(tmp_path)))
    return tmp_path / 'timoncfg_state.json'


@pytest.mark.asyncio
async def test_host_tags_exposed_to_frontends(tmp_path, monkeypatch):
    cfg_path = compile_hosts(tmp_path, {
        'web': {'addr': 'web.example.test', 'tags': ['production', 'http'],
                'other_data': {'region': 'EU'}},
        'db': {'addr': 'db.example.test', 'tags': ['production', 'database']},
        'untagged': {'addr': 'untagged.example.test'},
        'empty': {'addr': 'empty.example.test', 'tags': []},
        'null': {'addr': 'null.example.test', 'tags': None},
    })
    config = json.loads(cfg_path.read_text())
    assert config['hosts']['web']['tags'] == ['production', 'http']
    monkeypatch.setattr(
        app, 'tmoncfg', SimpleNamespace(fname=str(cfg_path)), raising=False
    )
    response = await app.test_client().get(f'{URL_PREFIX}/api/backport/hosts/')
    assert response.status_code == 200
    hosts = await response.get_json()
    assert hosts['web']['tags'] == ['production', 'http']
    assert hosts['db']['tags'] == ['production', 'database']
    assert hosts['web']['other_data'] == {'region': 'EU'}
    assert hosts['db']['other_data'] == {}
    assert hosts['db']['uid'] is None
    for name in ('untagged', 'empty', 'null'):
        assert hosts[name]['tags'] == []
    # A frontend can filter across hosts by one tag.
    production = {name for name, host in hosts.items()
                  if 'production' in host['tags']}
    assert production == {'web', 'db'}


@pytest.mark.parametrize(
    'tags', ['production', {'environment': 'production'}, [1], [''], ['  ']]
)
def test_invalid_host_tags_fail_with_clear_message(tmp_path, tags):
    with pytest.raises(
        ConfigError, match='web.*tags.*list of non-empty strings'
    ):
        compile_hosts(tmp_path, {'web': {'addr': 'web.example.test', 'tags': tags}})
