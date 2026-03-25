#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_ipv4
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard DNS dedicated IPv4 addresses
description:
  - Allocate and manage dedicated IPv4 addresses in AdGuard DNS.
  - Link and unlink dedicated IPv4 addresses to/from devices.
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
  state:
    description:
      - Desired state of the dedicated IPv4.
      - V(allocated) ensures an IPv4 is allocated (not linked).
      - V(linked) ensures an IPv4 is allocated and linked to a device.
      - V(unlinked) ensures an IPv4 is unlinked from a device.
    type: str
    choices: [allocated, linked, unlinked]
    default: allocated
  ip:
    description:
      - Specific IPv4 address to manage.
      - Required when O(state=linked) or O(state=unlinked).
    type: str
  device_id:
    description:
      - Device ID to link the IPv4 address to.
      - Required when O(state=linked).
    type: str
'''

EXAMPLES = r'''
- name: Allocate a new dedicated IPv4
  pumphouse_p.adguard.adguard_dns_ipv4:
    api_key: "{{ adguard_api_key }}"
    state: allocated
  register: ipv4

- name: Link IPv4 to device
  pumphouse_p.adguard.adguard_dns_ipv4:
    api_key: "{{ adguard_api_key }}"
    state: linked
    ip: "94.140.14.15"
    device_id: "b3e82cd1"

- name: Unlink IPv4 from device
  pumphouse_p.adguard.adguard_dns_ipv4:
    api_key: "{{ adguard_api_key }}"
    state: unlinked
    ip: "94.140.14.15"
    device_id: "b3e82cd1"

- name: Allocate and link in one play
  pumphouse_p.adguard.adguard_dns_ipv4:
    api_key: "{{ adguard_api_key }}"
    state: allocated
  register: new_ip

- name: Link the newly allocated IP
  pumphouse_p.adguard.adguard_dns_ipv4:
    api_key: "{{ adguard_api_key }}"
    state: linked
    ip: "{{ new_ip.ipv4.ip }}"
    device_id: "b3e82cd1"
'''

RETURN = r'''
ipv4:
  description: Dedicated IPv4 address information
  returned: when state is allocated or linked
  type: dict
  sample:
    ip: "94.140.14.15"
    device_id: "b3e82cd1"
allocated_addresses:
  description: List of all allocated IPv4 addresses
  returned: always
  type: list
  sample:
    - ip: "94.140.14.15"
      device_id: "b3e82cd1"
    - ip: "94.140.14.16"
      device_id: null
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def find_ipv4_by_address(addresses, ip):
    """Find IPv4 address in list by IP"""
    for addr in addresses:
        if addr.get('ip') == ip:
            return addr
    return None


def ensure_allocated(module, api):
    """Ensure an IPv4 address is allocated"""
    changed = False
    ipv4 = None

    # Check current allocations
    allocated = api.list_dedicated_ipv4()

    # Find vacant IP if any
    vacant_ip = None
    for addr in allocated:
        if addr.get('device_id') is None:
            vacant_ip = addr
            break

    if vacant_ip:
        # Already have a vacant IP
        ipv4 = vacant_ip
    else:
        # Need to allocate new IP
        if not module.check_mode:
            ipv4 = api.allocate_dedicated_ipv4()
        changed = True

    return {
        'changed': changed,
        'ipv4': ipv4,
        'allocated_addresses': allocated if not changed else api.list_dedicated_ipv4()
    }


def ensure_linked(module, api):
    """Ensure IPv4 is linked to device"""
    ip = module.params['ip']
    device_id = module.params['device_id']

    if not ip:
        module.fail_json(msg="ip is required when state is linked")
    if not device_id:
        module.fail_json(msg="device_id is required when state is linked")

    changed = False

    # Check current allocations
    allocated = api.list_dedicated_ipv4()
    ipv4 = find_ipv4_by_address(allocated, ip)

    if not ipv4:
        module.fail_json(msg=f"IPv4 address {ip} not found in allocated addresses")

    # Check if already linked to this device
    if ipv4.get('device_id') == device_id:
        # Already linked
        pass
    elif ipv4.get('device_id') is not None:
        # Linked to different device
        module.fail_json(
            msg=f"IPv4 {ip} is already linked to device {ipv4.get('device_id')}"
        )
    else:
        # Not linked, link it
        if not module.check_mode:
            api.link_dedicated_ipv4(device_id, ip)
            allocated = api.list_dedicated_ipv4()
            ipv4 = find_ipv4_by_address(allocated, ip)
        changed = True

    return {
        'changed': changed,
        'ipv4': ipv4,
        'allocated_addresses': allocated
    }


def ensure_unlinked(module, api):
    """Ensure IPv4 is unlinked from device"""
    ip = module.params['ip']
    device_id = module.params['device_id']

    if not ip:
        module.fail_json(msg="ip is required when state is unlinked")
    if not device_id:
        module.fail_json(msg="device_id is required when state is unlinked")

    changed = False

    # Check current allocations
    allocated = api.list_dedicated_ipv4()
    ipv4 = find_ipv4_by_address(allocated, ip)

    if not ipv4:
        module.fail_json(msg=f"IPv4 address {ip} not found in allocated addresses")

    # Check if linked to this device
    if ipv4.get('device_id') == device_id:
        # Linked, unlink it
        if not module.check_mode:
            api.unlink_dedicated_ipv4(device_id, ip)
            allocated = api.list_dedicated_ipv4()
        changed = True
    elif ipv4.get('device_id') is None:
        # Already unlinked
        pass
    else:
        # Linked to different device
        module.fail_json(
            msg=f"IPv4 {ip} is linked to device {ipv4.get('device_id')}, not {device_id}"
        )

    return {
        'changed': changed,
        'allocated_addresses': allocated
    }


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        state=dict(type='str', default='allocated', choices=['allocated', 'linked', 'unlinked']),
        ip=dict(type='str'),
        device_id=dict(type='str')
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True,
        required_if=[
            ('state', 'linked', ['ip', 'device_id']),
            ('state', 'unlinked', ['ip', 'device_id'])
        ]
    )

    api = AdGuardDNSAPI(module)

    state = module.params['state']

    try:
        if state == 'allocated':
            result = ensure_allocated(module, api)
        elif state == 'linked':
            result = ensure_linked(module, api)
        else:  # unlinked
            result = ensure_unlinked(module, api)

        module.exit_json(**result)

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
