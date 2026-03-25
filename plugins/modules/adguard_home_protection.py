#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_home_protection
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard Home protection features
description:
  - Enable or disable parental control, safe browsing, and safe search.
  - These are global protection settings that apply to all clients unless overridden.
  - See U(https://github.com/AdguardTeam/AdGuardHome/wiki) for documentation.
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
  parental_enabled:
    description:
      - Enable or disable parental control.
      - Blocks adult content.
    type: bool
  safebrowsing_enabled:
    description:
      - Enable or disable safe browsing.
      - Blocks malicious and phishing sites.
    type: bool
  safesearch_enabled:
    description:
      - Enable or disable safe search.
      - Forces safe search on major search engines.
    type: bool
'''

EXAMPLES = r'''
- name: Enable all protection features
  pumphouse_p.adguard.adguard_home_protection:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
    parental_enabled: true
    safebrowsing_enabled: true
    safesearch_enabled: true

- name: Enable parental control only
  pumphouse_p.adguard.adguard_home_protection:
    username: admin
    password: "{{ adguard_password }}"
    parental_enabled: true

- name: Disable safe browsing
  pumphouse_p.adguard.adguard_home_protection:
    username: admin
    password: "{{ adguard_password }}"
    safebrowsing_enabled: false

- name: Enable safe search for family protection
  pumphouse_p.adguard.adguard_home_protection:
    username: admin
    password: "{{ adguard_password }}"
    parental_enabled: true
    safesearch_enabled: true
'''

RETURN = r'''
protection_status:
  description: Current protection status
  returned: always
  type: dict
  sample:
    parental_enabled: true
    safebrowsing_enabled: true
    safesearch_enabled: true
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_home_api import (
    AdGuardHomeAPI,
    adguard_home_argument_spec
)


def main():
    argument_spec = adguard_home_argument_spec()
    argument_spec.update(
        parental_enabled=dict(type='bool'),
        safebrowsing_enabled=dict(type='bool'),
        safesearch_enabled=dict(type='bool')
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True,
        required_one_of=[
            ['parental_enabled', 'safebrowsing_enabled', 'safesearch_enabled']
        ]
    )

    api = AdGuardHomeAPI(module)

    parental_enabled = module.params.get('parental_enabled')
    safebrowsing_enabled = module.params.get('safebrowsing_enabled')
    safesearch_enabled = module.params.get('safesearch_enabled')

    changed = False

    try:
        status = {}

        # Handle parental control
        if parental_enabled is not None:
            current_status = api.get_parental_status()
            current_enabled = current_status.get('enabled', False)

            if current_enabled != parental_enabled:
                if not module.check_mode:
                    api.set_parental_status(parental_enabled)
                    current_status = api.get_parental_status()
                changed = True

            status['parental_enabled'] = current_status.get('enabled')

        # Handle safe browsing
        if safebrowsing_enabled is not None:
            current_status = api.get_safebrowsing_status()
            current_enabled = current_status.get('enabled', False)

            if current_enabled != safebrowsing_enabled:
                if not module.check_mode:
                    api.set_safebrowsing_status(safebrowsing_enabled)
                    current_status = api.get_safebrowsing_status()
                changed = True

            status['safebrowsing_enabled'] = current_status.get('enabled')

        # Handle safe search
        if safesearch_enabled is not None:
            current_status = api.get_safesearch_status()
            current_enabled = current_status.get('enabled', False)

            if current_enabled != safesearch_enabled:
                if not module.check_mode:
                    api.set_safesearch_status(safesearch_enabled)
                    current_status = api.get_safesearch_status()
                changed = True

            status['safesearch_enabled'] = current_status.get('enabled')

        module.exit_json(
            changed=changed,
            protection_status=status
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
