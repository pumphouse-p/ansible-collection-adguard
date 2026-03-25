#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_home_client
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard Home clients
description:
  - Create, update, and delete clients in AdGuard Home.
  - Clients can have custom filtering rules, parental controls, and other settings.
  - See U(https://github.com/AdguardTeam/AdGuardHome/wiki/Clients) for documentation.
version_added: "1.0.0"
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
options:
  username:
    description:
      - AdGuard Home admin username.
      - Can be specified via E(ADGUARD_USERNAME) environment variable.
    type: str
    required: true
  password:
    description:
      - AdGuard Home admin password.
      - Can be specified via E(ADGUARD_PASSWORD) environment variable.
    type: str
    required: true
  url:
    description:
      - AdGuard Home URL.
      - Can be specified via E(ADGUARD_URL) environment variable.
    type: str
    default: http://localhost:3000
  validate_certs:
    description:
      - Whether to validate SSL certificates.
    type: bool
    default: true
  name:
    description:
      - Client name/identifier.
      - Required for all operations.
    type: str
    required: true
  ids:
    description:
      - List of client identifiers (IP, MAC, ClientID).
      - Required when creating a client.
    type: list
    elements: str
  use_global_settings:
    description:
      - Use global filtering settings for this client.
    type: bool
  filtering_enabled:
    description:
      - Enable filtering for this client.
    type: bool
  parental_enabled:
    description:
      - Enable parental control for this client.
    type: bool
  safebrowsing_enabled:
    description:
      - Enable safe browsing for this client.
    type: bool
  safesearch_enabled:
    description:
      - Enable safe search for this client.
    type: bool
  use_global_blocked_services:
    description:
      - Use global blocked services settings.
    type: bool
  blocked_services:
    description:
      - List of services to block for this client.
    type: list
    elements: str
  upstreams:
    description:
      - Custom upstream DNS servers for this client.
    type: list
    elements: str
  tags:
    description:
      - Tags for organizing clients.
    type: list
    elements: str
  state:
    description:
      - Desired state of the client.
      - V(present) ensures the client exists.
      - V(absent) ensures the client is deleted.
    type: str
    choices: [present, absent]
    default: present
'''

EXAMPLES = r'''
- name: Create a client with basic settings
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
    name: "Kids Device"
    ids:
      - "192.168.1.100"
      - "AA:BB:CC:DD:EE:FF"
    filtering_enabled: true
    parental_enabled: true
    safesearch_enabled: true
    state: present

- name: Create client with custom DNS servers
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    name: "Work Laptop"
    ids:
      - "192.168.1.101"
    filtering_enabled: true
    upstreams:
      - "1.1.1.1"
      - "8.8.8.8"
    tags:
      - "work"
    state: present

- name: Block services for a client
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    name: "Teen Device"
    ids:
      - "192.168.1.102"
    use_global_blocked_services: false
    blocked_services:
      - "tiktok"
      - "instagram"
      - "snapchat"
    state: present

- name: Delete a client
  pumphouse_p.adguard.adguard_home_client:
    username: admin
    password: "{{ adguard_password }}"
    name: "Old Device"
    state: absent
'''

RETURN = r'''
client:
  description: Client information
  returned: when state is present
  type: dict
  sample:
    name: "Kids Device"
    ids:
      - "192.168.1.100"
    use_global_settings: false
    filtering_enabled: true
    parental_enabled: true
    safesearch_enabled: true
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_home_api import (
    AdGuardHomeAPI,
    adguard_home_argument_spec
)


def find_client_by_name(clients, name):
    """Find client by name"""
    for client in clients:
        if client.get('name') == name:
            return client
    return None


def build_client_data(module):
    """Build client data from module parameters"""
    data = {
        'name': module.params['name']
    }

    if module.params.get('ids') is not None:
        data['ids'] = module.params['ids']

    if module.params.get('use_global_settings') is not None:
        data['use_global_settings'] = module.params['use_global_settings']

    if module.params.get('filtering_enabled') is not None:
        data['filtering_enabled'] = module.params['filtering_enabled']

    if module.params.get('parental_enabled') is not None:
        data['parental_enabled'] = module.params['parental_enabled']

    if module.params.get('safebrowsing_enabled') is not None:
        data['safebrowsing_enabled'] = module.params['safebrowsing_enabled']

    if module.params.get('safesearch_enabled') is not None:
        data['safesearch_enabled'] = module.params['safesearch_enabled']

    if module.params.get('use_global_blocked_services') is not None:
        data['use_global_blocked_services'] = module.params['use_global_blocked_services']

    if module.params.get('blocked_services') is not None:
        data['blocked_services'] = module.params['blocked_services']

    if module.params.get('upstreams') is not None:
        data['upstreams'] = module.params['upstreams']

    if module.params.get('tags') is not None:
        data['tags'] = module.params['tags']

    return data


def clients_equal(client1, client2):
    """Compare two clients for equality"""
    fields = ['name', 'ids', 'use_global_settings', 'filtering_enabled',
              'parental_enabled', 'safebrowsing_enabled', 'safesearch_enabled',
              'use_global_blocked_services', 'blocked_services', 'upstreams', 'tags']

    for field in fields:
        val1 = client1.get(field)
        val2 = client2.get(field)

        # Handle None and empty list as equal
        if val1 is None:
            val1 = [] if field in ['ids', 'blocked_services', 'upstreams', 'tags'] else None
        if val2 is None:
            val2 = [] if field in ['ids', 'blocked_services', 'upstreams', 'tags'] else None

        # Compare lists
        if isinstance(val1, list) and isinstance(val2, list):
            if sorted(val1) != sorted(val2):
                return False
        elif val1 != val2:
            return False

    return True


def ensure_present(module, api):
    """Ensure client exists with desired configuration"""
    name = module.params['name']
    changed = False

    # Get existing clients
    clients = api.list_clients()
    existing_client = find_client_by_name(clients, name)

    # Build desired client data
    desired_client = build_client_data(module)

    if existing_client:
        # Client exists, check if update is needed
        if not clients_equal(existing_client, desired_client):
            if not module.check_mode:
                api.update_client(desired_client)
                clients = api.list_clients()
                existing_client = find_client_by_name(clients, name)
            changed = True
    else:
        # Client doesn't exist, create it
        if not module.params.get('ids'):
            module.fail_json(msg="ids is required when creating a new client")

        if not module.check_mode:
            api.add_client(desired_client)
            clients = api.list_clients()
            existing_client = find_client_by_name(clients, name)
        changed = True

    return {
        'changed': changed,
        'client': existing_client if existing_client else desired_client
    }


def ensure_absent(module, api):
    """Ensure client is deleted"""
    name = module.params['name']
    changed = False

    # Get existing clients
    clients = api.list_clients()
    existing_client = find_client_by_name(clients, name)

    if existing_client:
        if not module.check_mode:
            api.delete_client(name)
        changed = True

    return {'changed': changed}


def main():
    argument_spec = adguard_home_argument_spec()
    argument_spec.update(
        name=dict(type='str', required=True),
        ids=dict(type='list', elements='str'),
        use_global_settings=dict(type='bool'),
        filtering_enabled=dict(type='bool'),
        parental_enabled=dict(type='bool'),
        safebrowsing_enabled=dict(type='bool'),
        safesearch_enabled=dict(type='bool'),
        use_global_blocked_services=dict(type='bool'),
        blocked_services=dict(type='list', elements='str'),
        upstreams=dict(type='list', elements='str'),
        tags=dict(type='list', elements='str'),
        state=dict(type='str', default='present', choices=['present', 'absent'])
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardHomeAPI(module)

    state = module.params['state']

    try:
        if state == 'present':
            result = ensure_present(module, api)
        else:
            result = ensure_absent(module, api)

        module.exit_json(**result)

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
