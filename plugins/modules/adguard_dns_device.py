#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_device
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard DNS devices
description:
  - Create, update, and delete devices in AdGuard DNS.
  - Devices are used to identify and configure DNS filtering per device.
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
      - Device name.
      - Required when O(state=present).
    type: str
  device_id:
    description:
      - Device ID for update or delete operations.
      - Mutually exclusive with O(name) when O(state=absent).
    type: str
  device_type:
    description:
      - Device type.
      - Required when creating a new device.
    type: str
    choices:
      - WINDOWS
      - ANDROID
      - MAC
      - IOS
      - LINUX
      - ROUTER
      - SMART_TV
      - GAME_CONSOLE
      - UNKNOWN
  dns_server_id:
    description:
      - DNS server (profile) ID to attach the device to.
      - Required when creating a new device.
    type: str
  state:
    description:
      - Desired state of the device.
      - V(present) ensures the device exists.
      - V(absent) ensures the device is deleted.
    type: str
    choices: [present, absent]
    default: present
'''

EXAMPLES = r'''
- name: Create a new device
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ adguard_api_key }}"
    name: "My iPhone"
    device_type: IOS
    dns_server_id: "a9f29be1"
    state: present

- name: Update device name
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ adguard_api_key }}"
    device_id: "b3e82cd1"
    name: "Work iPhone"
    state: present

- name: Change device DNS server
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ adguard_api_key }}"
    device_id: "b3e82cd1"
    dns_server_id: "different_server_id"
    state: present

- name: Delete device by ID
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ adguard_api_key }}"
    device_id: "b3e82cd1"
    state: absent

- name: Delete device by name
  pumphouse_p.adguard.adguard_dns_device:
    api_key: "{{ adguard_api_key }}"
    name: "My iPhone"
    state: absent
'''

RETURN = r'''
device:
  description: Device information
  returned: when state is present
  type: dict
  sample:
    id: "b3e82cd1"
    name: "My iPhone"
    device_type: "IOS"
    dns_server_id: "a9f29be1"
    settings:
      protection_enabled: true
      detect_doh_auth_only: false
    dns_addresses:
      dns_over_https_url: "https://b3e82cd1.adguard-dns.com/dns-query"
      dns_over_tls_url: "tls://b3e82cd1.adguard-dns.com"
device_id:
  description: Device ID
  returned: when state is present
  type: str
  sample: "b3e82cd1"
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def find_device_by_name(api, name):
    """Find device by name"""
    devices = api.list_devices()
    for device in devices:
        if device.get('name') == name:
            return device
    return None


def ensure_present(module, api):
    """Ensure device exists with desired configuration"""
    device_id = module.params['device_id']
    name = module.params['name']
    device_type = module.params['device_type']
    dns_server_id = module.params['dns_server_id']

    changed = False
    device = None

    # Find existing device
    if device_id:
        device = api.get_device(device_id)
    elif name:
        device = find_device_by_name(api, name)

    if device:
        # Device exists, check if update is needed
        updates = {}

        if name and device.get('name') != name:
            updates['name'] = name

        if device_type and device.get('device_type') != device_type:
            updates['device_type'] = device_type

        if dns_server_id and device.get('dns_server_id') != dns_server_id:
            updates['dns_server_id'] = dns_server_id

        if updates:
            if not module.check_mode:
                api.update_device(device['id'], **updates)
                device = api.get_device(device['id'])
            changed = True
    else:
        # Device doesn't exist, create it
        if not name:
            module.fail_json(msg="name is required when creating a new device")
        if not device_type:
            module.fail_json(msg="device_type is required when creating a new device")
        if not dns_server_id:
            module.fail_json(msg="dns_server_id is required when creating a new device")

        if not module.check_mode:
            device = api.create_device(name, device_type, dns_server_id)
        changed = True

    result = {
        'changed': changed,
        'device': device,
        'device_id': device['id'] if device else None
    }

    return result


def ensure_absent(module, api):
    """Ensure device is deleted"""
    device_id = module.params['device_id']
    name = module.params['name']

    changed = False
    device = None

    # Find device to delete
    if device_id:
        try:
            device = api.get_device(device_id)
        except Exception:
            # Device doesn't exist
            pass
    elif name:
        device = find_device_by_name(api, name)
    else:
        module.fail_json(msg="Either device_id or name is required when state is absent")

    if device:
        if not module.check_mode:
            api.delete_device(device['id'])
        changed = True

    return {'changed': changed}


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        name=dict(type='str'),
        device_id=dict(type='str'),
        device_type=dict(
            type='str',
            choices=['WINDOWS', 'ANDROID', 'MAC', 'IOS', 'LINUX', 'ROUTER', 'SMART_TV', 'GAME_CONSOLE', 'UNKNOWN']
        ),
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
