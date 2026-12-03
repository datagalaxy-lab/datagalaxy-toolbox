from toolbox.api.datagalaxy_api_modules import DataGalaxyApiModules
from toolbox.api.datagalaxy_api_workspaces import DataGalaxyApiWorkspace
from toolbox.api.http_client import HttpClient
from toolbox.commands.copy_module import copy_module


# Mocks

def mock_list_objects_on_source_workspace(self, workspace_name):
    if workspace_name == 'workspace_source':
        return [[
            {
                'id': 'domain_id',
                'path': '\\domain',
                'functionalPath': '\\Domain',
                'typePath': '\\Glossary',
                'attributes': {'summary': 'Domain summary'},
            },
            {
                'id': 'term_id',
                'path': '\\domain\\term',
                'functionalPath': '\\Domain\\Term',
                'typePath': '\\Glossary\\Term',
                'attributes': {'description': 'Term description'},
            },
        ]]
    return []


# Scenarios

def test_copy_objects_when_no_object_on_target(mocker):
    # GIVEN
    workspaces = mocker.patch.object(DataGalaxyApiWorkspace, 'list_workspaces', autospec=True)
    workspaces.return_value = ['workspace_source', 'workspace_target']
    workspace_source_mock = mocker.patch.object(DataGalaxyApiWorkspace, 'get_workspace', autospec=True)
    workspace_source_mock.return_value = {'name': 'workspace', 'defaultVersionId': 'versionId', 'isVersioningEnabled': False}
    objects_on_source_workspace_mock = mocker.patch.object(
        DataGalaxyApiModules,
        'list_objects',
        autospec=True
    )
    objects_on_source_workspace_mock.side_effect = mock_list_objects_on_source_workspace
    bulk_upsert_objects_on_target_workspace_mock = mocker.patch.object(
        DataGalaxyApiModules,
        'bulk_upsert_tree',
        autospec=True
    )
    bulk_upsert_objects_on_target_workspace_mock.return_value = 0

    # THEN
    http_client = HttpClient(verify_ssl=True)
    result = copy_module(
        module="Glossary",
        url_source='url_source',
        token_source='token_source',
        url_target='url_target',
        token_target='token_target',
        workspace_source_name='workspace_source',
        version_source_name=None,
        workspace_target_name='workspace_target',
        version_target_name=None,
        http_client=http_client
    )

    # ASSERT / VERIFY

    assert result == 0
    assert objects_on_source_workspace_mock.call_count == 1
    assert bulk_upsert_objects_on_target_workspace_mock.call_count == 1


def test_remove_tags_recursively():
    from toolbox.api.datagalaxy_api import remove_tags
    node = {'name': 'a', 'tags': ['x'], 'children': [{'name': 'b', 'tags': ['y'], 'children': [{'name': 'c', 'tags': ['z']}]}]}
    remove_tags(node)
    assert 'tags' not in node
    assert 'tags' not in node['children'][0]
    assert 'tags' not in node['children'][0]['children'][0]
