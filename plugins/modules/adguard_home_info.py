#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_home_info
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Retrieve AdGuard Home information and statistics
description:
  - Get status information, statistics, and configuration from AdGuard Home.
  - Useful for monitoring and gathering facts about your AdGuard Home instance.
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
  gather:
    description:
      - What information to gather.
      - V(all) gathers all available information.
      - V(status) gathers basic status information.
      - V(stats) gathers statistics only.
      - V(filtering) gathers filtering configuration.
      - V(protection) gathers protection settings.
    type: str
    choices: [all, status, stats, filtering, protection]
    default: all
'''

EXAMPLES = r'''
- name: Get all information
  pumphouse_p.adguard.adguard_home_info:
    username: admin
    password: "{{ adguard_password }}"
    url: http://192.168.1.1:3000
  register: adguard_info

- name: Get only statistics
  pumphouse_p.adguard.adguard_home_info:
    username: admin
    password: "{{ adguard_password }}"
    gather: stats
  register: stats

- name: Display blocked queries
  pumphouse_p.adguard.adguard_home_info:
    username: admin
    password: "{{ adguard_password }}"
    gather: stats
  register: stats

- name: Display stats
  ansible.builtin.debug:
    msg: "Blocked: {{ stats.statistics.num_blocked_filtering }} queries"

- name: Check if filtering is enabled
  pumphouse_p.adguard.adguard_home_info:
    username: admin
    password: "{{ adguard_password }}"
    gather: filtering
  register: filtering

- name: Assert filtering is enabled
  ansible.builtin.assert:
    that:
      - filtering.filtering_status.enabled
    fail_msg: "Filtering is not enabled!"
'''

RETURN = r'''
status:
  description: AdGuard Home status
  returned: when gather includes status or all
  type: dict
  sample:
    version: "v0.107.43"
    running: true
    dns_port: 53
    http_port: 3000
    protection_enabled: true
statistics:
  description: Query statistics
  returned: when gather includes stats or all
  type: dict
  sample:
    num_dns_queries: 12345
    num_blocked_filtering: 5432
    num_replaced_safebrowsing: 12
    num_replaced_parental: 5
    avg_processing_time: 0.123
filtering_status:
  description: Filtering configuration
  returned: when gather includes filtering or all
  type: dict
  sample:
    enabled: true
    filters_update_interval: 24
    user_rules_count: 10
protection_status:
  description: Protection settings
  returned: when gather includes protection or all
  type: dict
  sample:
    parental_enabled: true
    safebrowsing_enabled: true
    safesearch_enabled: false
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_home_api import (
    AdGuardHomeAPI,
    adguard_home_argument_spec
)


def main():
    argument_spec = adguard_home_argument_spec()
    argument_spec.update(
        gather=dict(
            type='str',
            default='all',
            choices=['all', 'status', 'stats', 'filtering', 'protection']
        )
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardHomeAPI(module)

    gather = module.params['gather']

    try:
        result = {'changed': False}

        # Gather status
        if gather in ['all', 'status']:
            result['status'] = api.get_status()

        # Gather statistics
        if gather in ['all', 'stats']:
            result['statistics'] = api.get_stats()

        # Gather filtering status
        if gather in ['all', 'filtering']:
            result['filtering_status'] = api.get_filtering_status()

        # Gather protection status
        if gather in ['all', 'protection']:
            protection = {}

            parental = api.get_parental_status()
            protection['parental_enabled'] = parental.get('enabled', False)

            safebrowsing = api.get_safebrowsing_status()
            protection['safebrowsing_enabled'] = safebrowsing.get('enabled', False)

            safesearch = api.get_safesearch_status()
            protection['safesearch_enabled'] = safesearch.get('enabled', False)

            result['protection_status'] = protection

        module.exit_json(**result)

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
