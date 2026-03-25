#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_web_services_info
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Retrieve AdGuard DNS web services information
description:
  - Retrieve information about web services that can be blocked in AdGuard DNS.
  - Web services can be blocked using the adguard_dns_server_settings module.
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
  service_id:
    description:
      - Specific service ID to retrieve information for.
      - If not specified, all web services are returned.
    type: str
'''

EXAMPLES = r'''
- name: Get all available web services
  pumphouse_p.adguard.adguard_dns_web_services_info:
    api_key: "{{ adguard_api_key }}"
  register: services

- name: Display service names
  ansible.builtin.debug:
    msg: "{{ item.name }} ({{ item.id }})"
  loop: "{{ services.web_services }}"

- name: Get specific service information
  pumphouse_p.adguard.adguard_dns_web_services_info:
    api_key: "{{ adguard_api_key }}"
    service_id: "instagram"
  register: instagram_service

- name: Get all service IDs for blocking
  pumphouse_p.adguard.adguard_dns_web_services_info:
    api_key: "{{ adguard_api_key }}"
  register: all_services

- name: Create blocked services list
  ansible.builtin.set_fact:
    services_to_block:
      - id: "{{ item.id }}"
        enabled: true
  loop: "{{ all_services.web_services }}"
  when: item.id in ['tiktok', 'instagram', 'snapchat']
'''

RETURN = r'''
web_services:
  description: List of available web services
  returned: always
  type: list
  elements: dict
  sample:
    - id: "9gag"
      name: "9GAG"
      icon_svg: "<svg><path d=\"...\"/></svg>"
    - id: "instagram"
      name: "Instagram"
      icon_svg: "<svg><path d=\"...\"/></svg>"
service_count:
  description: Number of web services returned
  returned: always
  type: int
  sample: 150
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        service_id=dict(type='str')
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardDNSAPI(module)

    service_id = module.params.get('service_id')

    try:
        # Get all web services
        web_services = api.list_web_services()

        # Filter to specific ID if requested
        if service_id:
            web_services = [s for s in web_services if s.get('id') == service_id]

        module.exit_json(
            changed=False,
            web_services=web_services,
            service_count=len(web_services)
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
