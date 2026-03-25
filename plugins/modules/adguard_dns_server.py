#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_server
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard DNS servers (profiles)
description:
  - Create, update, and delete DNS servers (profiles) in AdGuard DNS.
  - DNS servers define filtering configurations that can be applied to multiple devices.
  - See U(https://api.adguard-dns.io/static/api/API.html) for API documentation.
version_added: "1.0.0"
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
options:
  api_key:
    description:
      - AdGuard DNS API key.
      - Can be specified via E(ADGUARD_API_KEY) environment variable.
    type: str
    required: true
  api_url:
    description:
      - AdGuard DNS API URL.
      - Can be specified via E(ADGUARD_API_URL) environment variable.
    type: str
    default: https://api.adguard-dns.io
  validate_certs:
    description:
      - Whether to validate SSL certificates.
    type: bool
    default: true
  name:
    description:
      - DNS server name.
      - Required when O(state=present).
    type: str
  dns_server_id:
    description:
      - DNS server ID for update or delete operations.
      - Mutually exclusive with O(name) when O(state=absent).
    type: str
  state:
    description:
      - Desired state of the DNS server.
      - V(present) ensures the DNS server exists.
      - V(absent) ensures the DNS server is deleted.
      - Note that the default DNS server cannot be deleted.
    type: str
    choices: [present, absent]
    default: present
'''

EXAMPLES = r'''
- name: Create a new DNS server (profile)
  pumphouse_p.adguard.adguard_dns_server:
    api_key: "{{ adguard_api_key }}"
    name: "Family Profile"
    state: present

- name: Update DNS server name
  pumphouse_p.adguard.adguard_dns_server:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    name: "Home Network"
    state: present

- name: Delete DNS server by ID
  pumphouse_p.adguard.adguard_dns_server:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    state: absent

- name: Delete DNS server by name
  pumphouse_p.adguard.adguard_dns_server:
    api_key: "{{ adguard_api_key }}"
    name: "Old Profile"
    state: absent
'''

RETURN = r'''
dns_server:
  description: DNS server information
  returned: when state is present
  type: dict
  sample:
    id: "a9f29be1"
    name: "Family Profile"
    default: false
    device_ids: ["b3e82cd1", "c4f93de2"]
    settings:
      protection_enabled: true
      block_chrome_prefetch: true
dns_server_id:
  description: DNS server ID
  returned: when state is present
  type: str
  sample: "a9f29be1"
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def find_dns_server_by_name(api, name):
    """Find DNS server by name"""
    dns_servers = api.list_dns_servers()
    for server in dns_servers:
        if server.get('name') == name:
            return server
    return None


def ensure_present(module, api):
    """Ensure DNS server exists with desired configuration"""
    dns_server_id = module.params['dns_server_id']
    name = module.params['name']

    changed = False
    dns_server = None

    # Find existing DNS server
    if dns_server_id:
        dns_server = api.get_dns_server(dns_server_id)
    elif name:
        dns_server = find_dns_server_by_name(api, name)

    if dns_server:
        # DNS server exists, check if update is needed
        if name and dns_server.get('name') != name:
            if not module.check_mode:
                api.update_dns_server(dns_server['id'], name)
                dns_server = api.get_dns_server(dns_server['id'])
            changed = True
    else:
        # DNS server doesn't exist, create it
        if not name:
            module.fail_json(msg="name is required when creating a new DNS server")

        if not module.check_mode:
            dns_server = api.create_dns_server(name)
        changed = True

    result = {
        'changed': changed,
        'dns_server': dns_server,
        'dns_server_id': dns_server['id'] if dns_server else None
    }

    return result


def ensure_absent(module, api):
    """Ensure DNS server is deleted"""
    dns_server_id = module.params['dns_server_id']
    name = module.params['name']

    changed = False
    dns_server = None

    # Find DNS server to delete
    if dns_server_id:
        try:
            dns_server = api.get_dns_server(dns_server_id)
        except Exception:
            # DNS server doesn't exist
            pass
    elif name:
        dns_server = find_dns_server_by_name(api, name)
    else:
        module.fail_json(msg="Either dns_server_id or name is required when state is absent")

    if dns_server:
        # Check if it's the default DNS server
        if dns_server.get('default', False):
            module.fail_json(msg="Cannot delete the default DNS server")

        if not module.check_mode:
            api.delete_dns_server(dns_server['id'])
        changed = True

    return {'changed': changed}


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        name=dict(type='str'),
        dns_server_id=dict(type='str'),
        state=dict(type='str', default='present', choices=['present', 'absent'])
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True,
        required_if=[
            ('state', 'present', ['name'], False)
        ]
    )

    api = AdGuardDNSAPI(module)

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
