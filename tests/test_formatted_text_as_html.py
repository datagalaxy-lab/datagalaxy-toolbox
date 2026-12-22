from unittest.mock import MagicMock

import pytest

from toolbox.api.datagalaxy_api_modules import DataGalaxyApiModules


def make_api(formatted_text_as_html):
    response = MagicMock(status_code=200)
    response.json.return_value = {'results': [], 'next_page': None}
    http_client = MagicMock()
    http_client.get.return_value = response
    api = DataGalaxyApiModules(
        url='url', token='token', workspace={'versionId': 'v1'}, module='DataProcessing',
        formatted_text_as_html=formatted_text_as_html, http_client=http_client
    )
    return api, http_client


@pytest.mark.parametrize("value, expected", [(True, 'true'), (False, 'false')])
def test_formatted_text_param_sent(value, expected):
    api, http_client = make_api(value)
    api.list_objects('ws')
    api.list_object_items('ws', parent_id='p1')
    api.module = 'Dictionary'
    api.list_children_objects('ws', 'p1', 'fields')
    for call in http_client.get.call_args_list:
        assert call.kwargs['params']['formattedTextAsHtml'] == expected


def test_formatted_text_param_not_sent_by_default():
    api, http_client = make_api(None)
    api.list_objects('ws', include_links=True)
    assert 'formattedTextAsHtml' not in http_client.get.call_args.kwargs['params']
