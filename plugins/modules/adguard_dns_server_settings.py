#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns_server_settings
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 3.6
short_description: Manage AdGuard DNS server settings
description:
  - Update DNS server (profile) settings in AdGuard DNS.
  - Settings include protection, parental controls, safe browsing, filter lists, and user rules.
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
  dns_server_id:
    description:
      - DNS server ID to update settings for.
    type: str
    required: true
  protection_enabled:
    description:
      - Enable or disable DNS filtering protection.
    type: bool
  block_chrome_prefetch:
    description:
      - Block prefetch proxy in Google Chrome.
    type: bool
  block_firefox_canary:
    description:
      - Block Firefox Canary domain.
    type: bool
  block_private_relay:
    description:
      - Block Apple Private Relay.
    type: bool
  ip_log_enabled:
    description:
      - Enable IP address logging in query logs.
    type: bool
  auto_connect_devices_enabled:
    description:
      - Approval for auto-connecting devices through a specific link type.
    type: bool
  filter_lists_enabled:
    description:
      - Enable or disable all filter lists.
    type: bool
  filter_lists:
    description:
      - List of filter configurations.
      - Each item should have V(filter_id) and V(enabled) keys.
    type: list
    elements: dict
    suboptions:
      filter_id:
        description: Filter identifier
        type: str
        required: true
      enabled:
        description: Whether this filter is enabled
        type: bool
        required: true
  user_rules_enabled:
    description:
      - Enable or disable user-defined rules.
    type: bool
  user_rules:
    description:
      - List of custom filtering rules.
      - Uses AdGuard DNS filtering syntax.
    type: list
    elements: str
  safebrowsing_enabled:
    description:
      - Enable safe browsing protection.
    type: bool
  block_dangerous_domains:
    description:
      - Block known dangerous/malicious domains.
    type: bool
  block_newly_registered_domains:
    description:
      - Block newly registered domains (NRD).
    type: bool
  parental_enabled:
    description:
      - Enable parental control features.
    type: bool
  block_adult_websites:
    description:
      - Block adult/pornographic content.
    type: bool
  safe_search_enabled:
    description:
      - Enforce safe search on search engines.
    type: bool
  youtube_safe_search_enabled:
    description:
      - Enforce safe search on YouTube.
    type: bool
  blocked_services:
    description:
      - List of web services to block.
      - Each item should have V(id) and V(enabled) keys.
    type: list
    elements: dict
    suboptions:
      id:
        description: Web service identifier
        type: str
        required: true
      enabled:
        description: Whether this service is blocked
        type: bool
        required: true
'''

EXAMPLES = r'''
- name: Enable protection and safe browsing
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    protection_enabled: true
    safebrowsing_enabled: true
    block_dangerous_domains: true

- name: Configure parental controls
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    parental_enabled: true
    block_adult_websites: true
    safe_search_enabled: true
    youtube_safe_search_enabled: true

- name: Enable specific filter lists
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    filter_lists_enabled: true
    filter_lists:
      - filter_id: "adguard_dns_filter"
        enabled: true
      - filter_id: "adaway"
        enabled: true

- name: Add custom user rules
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    user_rules_enabled: true
    user_rules:
      - "||example.com^"
      - "@@||allowed.example.com^"

- name: Block specific services
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    parental_enabled: true
    blocked_services:
      - id: "instagram"
        enabled: true
      - id: "tiktok"
        enabled: true

- name: Comprehensive configuration
  pumphouse_p.adguard.adguard_dns_server_settings:
    api_key: "{{ adguard_api_key }}"
    dns_server_id: "a9f29be1"
    protection_enabled: true
    block_chrome_prefetch: true
    block_private_relay: true
    ip_log_enabled: false
    safebrowsing_enabled: true
    block_dangerous_domains: true
    block_newly_registered_domains: true
    filter_lists_enabled: true
    filter_lists:
      - filter_id: "adguard_dns_filter"
        enabled: true
'''

RETURN = r'''
dns_server:
  description: Updated DNS server information
  returned: always
  type: dict
  sample:
    id: "a9f29be1"
    name: "Family Profile"
    settings:
      protection_enabled: true
      safebrowsing_settings:
        enabled: true
        block_dangerous_domains: true
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.pumphouse_p.adguard.plugins.module_utils.adguard_dns_api import (
    AdGuardDNSAPI,
    adguard_dns_argument_spec
)


def build_settings_update(module, current_settings):
    """Build settings update dict and detect changes"""
    settings = {}
    changed = False

    # Top-level settings
    simple_fields = [
        'protection_enabled',
        'block_chrome_prefetch',
        'block_firefox_canary',
        'block_private_relay',
        'ip_log_enabled',
        'auto_connect_devices_enabled'
    ]

    for field in simple_fields:
        value = module.params.get(field)
        if value is not None:
            settings[field] = value
            if current_settings.get(field) != value:
                changed = True

    # Filter lists settings
    filter_lists_enabled = module.params.get('filter_lists_enabled')
    filter_lists = module.params.get('filter_lists')

    if filter_lists_enabled is not None or filter_lists is not None:
        filter_settings = {}

        if filter_lists_enabled is not None:
            filter_settings['enabled'] = filter_lists_enabled
            current_filter = current_settings.get('filter_lists_settings', {})
            if current_filter.get('enabled') != filter_lists_enabled:
                changed = True

        if filter_lists is not None:
            filter_settings['filter_list'] = filter_lists
            current_filter = current_settings.get('filter_lists_settings', {})
            if current_filter.get('filter_list') != filter_lists:
                changed = True

        if filter_settings:
            settings['filter_lists_settings'] = filter_settings

    # User rules settings
    user_rules_enabled = module.params.get('user_rules_enabled')
    user_rules = module.params.get('user_rules')

    if user_rules_enabled is not None or user_rules is not None:
        user_rules_settings = {}

        if user_rules_enabled is not None:
            user_rules_settings['enabled'] = user_rules_enabled
            current_user_rules = current_settings.get('user_rules_settings', {})
            if current_user_rules.get('enabled') != user_rules_enabled:
                changed = True

        if user_rules is not None:
            user_rules_settings['rules'] = user_rules
            current_user_rules = current_settings.get('user_rules_settings', {})
            if current_user_rules.get('rules') != user_rules:
                changed = True

        if user_rules_settings:
            settings['user_rules_settings'] = user_rules_settings

    # Safebrowsing settings
    safebrowsing_enabled = module.params.get('safebrowsing_enabled')
    block_dangerous = module.params.get('block_dangerous_domains')
    block_nrd = module.params.get('block_newly_registered_domains')

    if any(x is not None for x in [safebrowsing_enabled, block_dangerous, block_nrd]):
        safebrowsing_settings = {}
        current_safe = current_settings.get('safebrowsing_settings', {})

        if safebrowsing_enabled is not None:
            safebrowsing_settings['enabled'] = safebrowsing_enabled
            if current_safe.get('enabled') != safebrowsing_enabled:
                changed = True

        if block_dangerous is not None:
            safebrowsing_settings['block_dangerous_domains'] = block_dangerous
            if current_safe.get('block_dangerous_domains') != block_dangerous:
                changed = True

        if block_nrd is not None:
            safebrowsing_settings['block_nrd'] = block_nrd
            if current_safe.get('block_nrd') != block_nrd:
                changed = True

        if safebrowsing_settings:
            settings['safebrowsing_settings'] = safebrowsing_settings

    # Parental control settings
    parental_enabled = module.params.get('parental_enabled')
    block_adult = module.params.get('block_adult_websites')
    safe_search = module.params.get('safe_search_enabled')
    youtube_safe = module.params.get('youtube_safe_search_enabled')
    blocked_services = module.params.get('blocked_services')

    if any(x is not None for x in [parental_enabled, block_adult, safe_search, youtube_safe, blocked_services]):
        parental_settings = {}
        current_parental = current_settings.get('parental_control_settings', {})

        if parental_enabled is not None:
            parental_settings['enabled'] = parental_enabled
            if current_parental.get('enabled') != parental_enabled:
                changed = True

        if block_adult is not None:
            parental_settings['block_adult_websites_enabled'] = block_adult
            if current_parental.get('block_adult_websites_enabled') != block_adult:
                changed = True

        if safe_search is not None:
            parental_settings['engines_safe_search_enabled'] = safe_search
            if current_parental.get('engines_safe_search_enabled') != safe_search:
                changed = True

        if youtube_safe is not None:
            parental_settings['youtube_safe_search_enabled'] = youtube_safe
            if current_parental.get('youtube_safe_search_enabled') != youtube_safe:
                changed = True

        if blocked_services is not None:
            parental_settings['blocked_services'] = blocked_services
            if current_parental.get('blocked_services') != blocked_services:
                changed = True

        if parental_settings:
            settings['parental_control_settings'] = parental_settings

    return settings, changed


def main():
    argument_spec = adguard_dns_argument_spec()
    argument_spec.update(
        dns_server_id=dict(type='str', required=True),
        protection_enabled=dict(type='bool'),
        block_chrome_prefetch=dict(type='bool'),
        block_firefox_canary=dict(type='bool'),
        block_private_relay=dict(type='bool'),
        ip_log_enabled=dict(type='bool'),
        auto_connect_devices_enabled=dict(type='bool'),
        filter_lists_enabled=dict(type='bool'),
        filter_lists=dict(
            type='list',
            elements='dict',
            options=dict(
                filter_id=dict(type='str', required=True),
                enabled=dict(type='bool', required=True)
            )
        ),
        user_rules_enabled=dict(type='bool'),
        user_rules=dict(type='list', elements='str'),
        safebrowsing_enabled=dict(type='bool'),
        block_dangerous_domains=dict(type='bool'),
        block_newly_registered_domains=dict(type='bool'),
        parental_enabled=dict(type='bool'),
        block_adult_websites=dict(type='bool'),
        safe_search_enabled=dict(type='bool'),
        youtube_safe_search_enabled=dict(type='bool'),
        blocked_services=dict(
            type='list',
            elements='dict',
            options=dict(
                id=dict(type='str', required=True),
                enabled=dict(type='bool', required=True)
            )
        )
    )

    module = AnsibleModule(
        argument_spec=argument_spec,
        supports_check_mode=True
    )

    api = AdGuardDNSAPI(module)

    dns_server_id = module.params['dns_server_id']

    try:
        # Get current DNS server
        dns_server = api.get_dns_server(dns_server_id)
        current_settings = dns_server.get('settings', {})

        # Build settings update
        settings, changed = build_settings_update(module, current_settings)

        if changed and not module.check_mode:
            api.update_dns_server_settings(dns_server_id, settings)
            dns_server = api.get_dns_server(dns_server_id)

        module.exit_json(
            changed=changed,
            dns_server=dns_server
        )

    except Exception as e:
        module.fail_json(msg=f"Module failed: {str(e)}")


if __name__ == '__main__':
    main()
