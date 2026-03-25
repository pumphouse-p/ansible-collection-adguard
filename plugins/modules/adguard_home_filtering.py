#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_home_filtering
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard Home filtering rules
description:
  - Manage custom filtering rules in AdGuard Home.
  - Enable or disable filtering globally.
  - Add, remove, or replace custom filtering rules.
  - See U(https://github.com/AdguardTeam/AdGuardHome/wiki/Hosts-Blocklists) for rule syntax.
version_added: "1.0.0"
attributes:
  check_mode:
    support: full
  diff_mode:
    support: partial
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
  enabled:
    description:
      - Enable or disable filtering globally.
    type: bool
  rules:
    description:
      - List of custom filtering rules.
      - Uses AdGuard filtering syntax.
      - When provided, replaces all existing rules.
    type: list
    elements: str
  state:
    description:
      - Whether to replace rules or add/remove.
      - V(present) replaces all rules with the provided list.
      - V(merged) adds rules to existing rules (not yet implemented).
    type: str
    choices: [present, merged]
    default: present
'''

EXAMPLES = r'''
- name: Enable filtering
  pumphouse_p.adguard.adguard_home_filtering:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
    enabled: true

- name: Set custom filtering rules
  pumphouse_p.adguard.adguard_home_filtering:
    username: admin
    password: "{{ adguard_password }}"
    rules:
      - "# Block ads"
      - "||ads.example.com^"
      - "||tracking.example.net^"
      - "# Allow specific domain"
      - "@@||allowed.example.com^"
      - "# Block by IP"
      - "127.0.0.1 badsite.com"
    state: present

- name: Clear all custom rules
  pumphouse_p.adguard.adguard_home_filtering:
    username: admin
    password: "{{ adguard_password }}"
    rules: []
    state: present

- name: Enable filtering and set rules
  pumphouse_p.adguard.adguard_home_filtering:
    username: admin
    password: "{{ adguard_password }}"
    enabled: true
    rules:
      - "||doubleclick.net^"
      - "||googleadservices.com^"
      - "||facebook.com^$third-party"
'''

RETURN = r'''
filtering_status:
  description: Current filtering status
  returned: always
  type: dict
  sample:
    enabled: true
    filters_update_interval: 24
    user_rules_count: 5
rules:
  description: Current filtering rules
  returned: when rules are managed
  type: list
  sample:
    - "||ads.example.com^"
    - "@@||allowed.example.com^"
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_home_api import (
    AdGuardHomeAPI,
    adguard_home_argument_spec
)


def main():
    argument_spec = adguard_home_argument_spec()
    argument_spec.update(
        enabled=dict(type='bool'),
        rules=dict(type='list', elements='str'),
        state=dict(type='str', default='present', choices=['present', 'merged'])
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardHomeAPI(module)

    enabled = module.params.get('enabled')
    rules = module.params.get('rules')
    state = module.params.get('state')

    changed = False

    try:
        # Get current status
        filtering_status = api.get_filtering_status()

        # Handle filtering enabled/disabled
        if enabled is not None:
            current_enabled = filtering_status.get('enabled', False)
            if current_enabled != enabled:
                if not module.check_mode:
                    api.set_filtering_status(enabled)
                    filtering_status = api.get_filtering_status()
                changed = True

        # Handle rules
        if rules is not None:
            current_rules = filtering_status.get('user_rules', [])

            # Normalize rules for comparison
            if isinstance(current_rules, str):
                current_rules = [r.strip() for r in current_rules.split('\n') if r.strip()]
            elif current_rules is None:
                current_rules = []

            new_rules = [r.strip() for r in rules if r.strip()]

            if sorted(current_rules) != sorted(new_rules):
                if not module.check_mode:
                    api.set_filtering_rules(new_rules)
                    filtering_status = api.get_filtering_status()
                    current_rules = new_rules
                changed = True
        else:
            current_rules = filtering_status.get('user_rules', [])
            if isinstance(current_rules, str):
                current_rules = [r.strip() for r in current_rules.split('\n') if r.strip()]

        module.exit_json(
            changed=changed,
            filtering_status=filtering_status,
            rules=current_rules
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
