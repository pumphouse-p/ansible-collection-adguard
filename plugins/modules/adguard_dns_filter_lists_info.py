#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_filter_lists_info
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Retrieve AdGuard DNS filter lists information
description:
  - Retrieve information about available filter lists in AdGuard DNS.
  - Filter lists can be enabled/disabled using the adguard_dns_server_settings module.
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
  filter_id:
    description:
      - Specific filter ID to retrieve information for.
      - If not specified, all filter lists are returned.
    type: str
'''

EXAMPLES = r'''
- name: Get all available filter lists
  pumphouse_p.adguard.adguard_dns_filter_lists_info:
    api_key: "{{ adguard_api_key }}"
  register: filters

- name: Display filter names
  ansible.builtin.debug:
    msg: "{{ item.name }}"
  loop: "{{ filters.filter_lists }}"

- name: Get specific filter information
  pumphouse_p.adguard.adguard_dns_filter_lists_info:
    api_key: "{{ adguard_api_key }}"
    filter_id: "adguard_dns_filter"
  register: adguard_filter

- name: Get all filter IDs
  pumphouse_p.adguard.adguard_dns_filter_lists_info:
    api_key: "{{ adguard_api_key }}"
  register: all_filters

- name: Show available filter categories
  ansible.builtin.debug:
    msg: "{{ all_filters.filter_lists | map(attribute='categories') | flatten | unique }}"
'''

RETURN = r'''
filter_lists:
  description: List of available filter lists
  returned: always
  type: list
  elements: dict
  sample:
    - filter_id: "adguard_dns_filter"
      name: "AdGuard DNS filter"
      description: "Filter composed of several other filters..."
      rules_count: 10000
      homepage_url: "https://github.com/AdguardTeam/AdGuardSDNSFilter"
      categories:
        - category: "GENERAL"
          description: "General purpose filter"
      tags: ["purpose:general"]
filter_count:
  description: Number of filter lists returned
  returned: always
  type: int
  sample: 25
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        filter_id=dict(type='str')
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardDNSAPI(module)

    filter_id = module.params.get('filter_id')

    try:
        # Get all filter lists
        filter_lists = api.list_filter_lists()

        # Filter to specific ID if requested
        if filter_id:
            filter_lists = [f for f in filter_lists if f.get('filter_id') == filter_id]

        module.exit_json(
            changed=False,
            filter_lists=filter_lists,
            filter_count=len(filter_lists)
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
