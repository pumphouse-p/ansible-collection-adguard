#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_home_rewrite
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard Home DNS rewrite rules
description:
  - Add, update, or remove DNS rewrite rules.
  - Rewrite rules allow you to override DNS responses for specific domains.
  - Useful for local network hostnames, blocking domains, or custom DNS responses.
  - See U(https://github.com/AdguardTeam/AdGuardHome/wiki/Configuration#dns-rewrites) for documentation.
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
  domain:
    description:
      - Domain name to rewrite.
      - Required for all operations.
    type: str
    required: true
  answer:
    description:
      - IP address or hostname to return for this domain.
      - Required when O(state=present).
    type: str
  state:
    description:
      - Desired state of the rewrite rule.
      - V(present) ensures the rewrite exists.
      - V(absent) ensures the rewrite is deleted.
    type: str
    choices: [present, absent]
    default: present
'''

EXAMPLES = r'''
- name: Add DNS rewrite for local server
  pumphouse_p.adguard.adguard_home_rewrite:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
    domain: "server.local"
    answer: "192.168.1.100"
    state: present

- name: Point domain to localhost
  pumphouse_p.adguard.adguard_home_rewrite:
    username: admin
    password: "{{ adguard_password }}"
    domain: "blocked.example.com"
    answer: "127.0.0.1"
    state: present

- name: Create CNAME rewrite
  pumphouse_p.adguard.adguard_home_rewrite:
    username: admin
    password: "{{ adguard_password }}"
    domain: "alias.local"
    answer: "server.local"
    state: present

- name: Delete rewrite rule
  pumphouse_p.adguard.adguard_home_rewrite:
    username: admin
    password: "{{ adguard_password }}"
    domain: "old.local"
    answer: "192.168.1.100"
    state: absent
'''

RETURN = r'''
rewrite:
  description: The DNS rewrite rule
  returned: when state is present
  type: dict
  sample:
    domain: "server.local"
    answer: "192.168.1.100"
rewrites:
  description: All current DNS rewrite rules
  returned: always
  type: list
  sample:
    - domain: "server.local"
      answer: "192.168.1.100"
    - domain: "nas.local"
      answer: "192.168.1.101"
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_home_api import (
    AdGuardHomeAPI,
    adguard_home_argument_spec
)


def find_rewrite(rewrites, domain, answer):
    """Find rewrite rule by domain and answer"""
    for rewrite in rewrites:
        if rewrite.get('domain') == domain and rewrite.get('answer') == answer:
            return rewrite
    return None


def ensure_present(module, api):
    """Ensure rewrite exists"""
    domain = module.params['domain']
    answer = module.params['answer']

    if not answer:
        module.fail_json(msg="answer is required when state is present")

    changed = False

    # Get existing rewrites
    rewrites = api.list_rewrites()
    existing = find_rewrite(rewrites, domain, answer)

    if not existing:
        if not module.check_mode:
            api.add_rewrite(domain, answer)
            rewrites = api.list_rewrites()
        changed = True

    return {
        'changed': changed,
        'rewrite': {'domain': domain, 'answer': answer},
        'rewrites': rewrites
    }


def ensure_absent(module, api):
    """Ensure rewrite is deleted"""
    domain = module.params['domain']
    answer = module.params['answer']

    if not answer:
        module.fail_json(msg="answer is required when state is absent")

    changed = False

    # Get existing rewrites
    rewrites = api.list_rewrites()
    existing = find_rewrite(rewrites, domain, answer)

    if existing:
        if not module.check_mode:
            api.delete_rewrite(domain, answer)
            rewrites = api.list_rewrites()
        changed = True

    return {
        'changed': changed,
        'rewrites': rewrites
    }


def main():
    argument_spec = adguard_home_argument_spec()
    argument_spec.update(
        domain=dict(type='str', required=True),
        answer=dict(type='str'),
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
