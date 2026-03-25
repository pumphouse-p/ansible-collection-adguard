#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_account_info
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Retrieve AdGuard DNS account information and limits
description:
  - Retrieve account limits and usage information from AdGuard DNS.
  - Shows limits for devices, DNS servers, dedicated IPs, rules, and requests.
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
'''

EXAMPLES = r'''
- name: Get account limits
  pumphouse_p.adguard.adguard_dns_account_info:
    api_key: "{{ adguard_api_key }}"
  register: account

- name: Display device limits
  ansible.builtin.debug:
    msg: "Devices: {{ account.limits.devices.used }}/{{ account.limits.devices.limit }}"

- name: Check if can create more devices
  ansible.builtin.debug:
    msg: "Can create {{ account.limits.devices.limit - account.limits.devices.used }} more devices"

- name: Display all limits
  ansible.builtin.debug:
    var: account.limits

- name: Fail if device limit reached
  ansible.builtin.fail:
    msg: "Device limit reached"
  when: account.limits.devices.used >= account.limits.devices.limit
'''

RETURN = r'''
limits:
  description: Account limits and usage information
  returned: always
  type: dict
  sample:
    devices:
      limit: 50
      used: 10
    dns_servers:
      limit: 10
      used: 3
    dedicated_ipv4:
      limit: 5
      used: 2
    user_rules:
      limit: 5000
      used: 150
    access_rules:
      limit: 1000
      used: 25
    requests:
      limit: 300000
      used: 125430
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def main():
    argument_spec = adguard_dns_argument_spec()

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardDNSAPI(module)

    try:
        # Get account limits
        limits = api.get_account_limits()

        module.exit_json(
            changed=False,
            limits=limits
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
