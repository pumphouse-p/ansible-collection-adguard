#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_device_settings
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard DNS device settings
description:
  - Update device-specific settings in AdGuard DNS.
  - Device settings control protection and DNS-over-HTTPS authentication.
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
  device_id:
    description:
      - Device ID to update settings for.
    type: str
    required: true
  protection_enabled:
    description:
      - Enable or disable protection for this device.
    type: bool
  detect_doh_auth_only:
    description:
      - Use only DNS-over-HTTPS with authentication.
      - When enabled, only authenticated DoH requests are processed.
    type: bool
'''

EXAMPLES = r'''
- name: Enable protection for device
  pumphouse_p.adguard.adguard_dns_device_settings:
    api_key: "{{ adguard_api_key }}"
    device_id: "b3e82cd1"
    protection_enabled: true

- name: Require DoH authentication
  pumphouse_p.adguard.adguard_dns_device_settings:
    api_key: "{{ adguard_api_key }}"
    device_id: "b3e82cd1"
    detect_doh_auth_only: true

- name: Configure multiple settings
  pumphouse_p.adguard.adguard_dns_device_settings:
    api_key: "{{ adguard_api_key }}"
    device_id: "b3e82cd1"
    protection_enabled: true
    detect_doh_auth_only: false
'''

RETURN = r'''
device:
  description: Updated device information
  returned: always
  type: dict
  sample:
    id: "b3e82cd1"
    name: "My iPhone"
    settings:
      protection_enabled: true
      detect_doh_auth_only: false
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        device_id=dict(type='str', required=True),
        protection_enabled=dict(type='bool'),
        detect_doh_auth_only=dict(type='bool')
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True,
        required_one_of=[
            ['protection_enabled', 'detect_doh_auth_only']
        ]
    )

    api = AdGuardDNSAPI(module)

    device_id = module.params['device_id']
    protection_enabled = module.params['protection_enabled']
    detect_doh_auth_only = module.params['detect_doh_auth_only']

    try:
        # Get current device
        device = api.get_device(device_id)
        current_settings = device.get('settings', {})

        # Build settings update
        settings = {}
        changed = False

        if protection_enabled is not None:
            settings['protection_enabled'] = protection_enabled
            if current_settings.get('protection_enabled') != protection_enabled:
                changed = True

        if detect_doh_auth_only is not None:
            settings['detect_doh_auth_only'] = detect_doh_auth_only
            if current_settings.get('detect_doh_auth_only') != detect_doh_auth_only:
                changed = True

        if changed and not module.check_mode:
            api.update_device_settings(device_id, settings)
            device = api.get_device(device_id)

        module.exit_json(
            changed=changed,
            device=device
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
