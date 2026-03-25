#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2023 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import json
from ansible.module_utils.urls import open_url
from ansible.module_utils.six.moves.urllib.error import HTTPError, URLError


class AdGuardDNSAPI:
    """
    AdGuard DNS API client for Ansible modules
    """

    def __init__(self, module):
        """
        Initialize AdGuard DNS API client
        :param module: Ansible module object
        """
        self.module = module
        self.api_key = module.params.get('api_key')
        self.base_url = module.params.get('api_url', 'https://api.adguard-dns.io')
        self.validate_certs = module.params.get('validate_certs', True)

        if not self.api_key:
            self.module.fail_json(msg='api_key is required')

    def _make_request(self, method, endpoint, data=None, params=None):
        """
        Make HTTP request to AdGuard DNS API
        :param method: HTTP method (GET, POST, PUT, DELETE)
        :param endpoint: API endpoint
        :param data: Request body data (for POST/PUT)
        :param params: Query parameters
        :return: Response data
        """
        url = f"{self.base_url}{endpoint}"

        # Add query parameters
        if params:
            query_string = '&'.join([f"{k}={v}" for k, v in params.items() if v is not None])
            if query_string:
                url = f"{url}?{query_string}"

        headers = {
            'Authorization': f'ApiKey {self.api_key}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

        body = None
        if data is not None:
            body = json.dumps(data)

        try:
            response = open_url(
                url,
                method=method,
                headers=headers,
                data=body,
                validate_certs=self.validate_certs,
                timeout=30
            )

            response_body = response.read()

            # Handle empty responses
            if not response_body:
                return None

            return json.loads(response_body)

        except HTTPError as e:
            error_body = e.read().decode('utf-8')
            try:
                error_data = json.loads(error_body)
                error_msg = error_data.get('message', str(e))
            except (ValueError, KeyError):
                error_msg = error_body if error_body else str(e)

            self.module.fail_json(
                msg=f"API request failed: {error_msg}",
                status_code=e.code,
                url=url,
                method=method
            )
        except URLError as e:
            self.module.fail_json(
                msg=f"Connection failed: {str(e)}",
                url=url
            )
        except Exception as e:
            self.module.fail_json(
                msg=f"Unexpected error: {str(e)}",
                url=url
            )

    def get(self, endpoint, params=None):
        """GET request"""
        return self._make_request('GET', endpoint, params=params)

    def post(self, endpoint, data=None, params=None):
        """POST request"""
        return self._make_request('POST', endpoint, data=data, params=params)

    def put(self, endpoint, data=None, params=None):
        """PUT request"""
        return self._make_request('PUT', endpoint, data=data, params=params)

    def delete(self, endpoint, params=None):
        """DELETE request"""
        return self._make_request('DELETE', endpoint, params=params)

    # Device operations
    def list_devices(self):
        """List all devices"""
        return self.get('/oapi/v1/devices')

    def get_device(self, device_id):
        """Get device by ID"""
        return self.get(f'/oapi/v1/devices/{device_id}')

    def create_device(self, name, device_type, dns_server_id):
        """Create new device"""
        data = {
            'name': name,
            'device_type': device_type,
            'dns_server_id': dns_server_id
        }
        return self.post('/oapi/v1/devices', data=data)

    def update_device(self, device_id, name=None, device_type=None, dns_server_id=None):
        """Update existing device"""
        data = {}
        if name is not None:
            data['name'] = name
        if device_type is not None:
            data['device_type'] = device_type
        if dns_server_id is not None:
            data['dns_server_id'] = dns_server_id

        return self.put(f'/oapi/v1/devices/{device_id}', data=data)

    def delete_device(self, device_id):
        """Delete device"""
        return self.delete(f'/oapi/v1/devices/{device_id}')

    def update_device_settings(self, device_id, settings):
        """Update device settings"""
        return self.put(f'/oapi/v1/devices/{device_id}/settings', data=settings)

    # DNS Server operations
    def list_dns_servers(self):
        """List all DNS servers"""
        return self.get('/oapi/v1/dns_servers')

    def get_dns_server(self, dns_server_id):
        """Get DNS server by ID"""
        return self.get(f'/oapi/v1/dns_servers/{dns_server_id}')

    def create_dns_server(self, name, settings=None):
        """Create new DNS server"""
        data = {'name': name}
        if settings:
            data['settings'] = settings
        return self.post('/oapi/v1/dns_servers', data=data)

    def update_dns_server(self, dns_server_id, name):
        """Update DNS server"""
        data = {'name': name}
        return self.put(f'/oapi/v1/dns_servers/{dns_server_id}', data=data)

    def delete_dns_server(self, dns_server_id):
        """Delete DNS server"""
        return self.delete(f'/oapi/v1/dns_servers/{dns_server_id}')

    def update_dns_server_settings(self, dns_server_id, settings):
        """Update DNS server settings"""
        return self.put(f'/oapi/v1/dns_servers/{dns_server_id}/settings', data=settings)

    # Dedicated IPv4 operations
    def list_dedicated_ipv4(self):
        """List allocated dedicated IPv4 addresses"""
        return self.get('/oapi/v1/dedicated_addresses/ipv4')

    def allocate_dedicated_ipv4(self):
        """Allocate new dedicated IPv4"""
        return self.post('/oapi/v1/dedicated_addresses/ipv4')

    def link_dedicated_ipv4(self, device_id, ip):
        """Link dedicated IPv4 to device"""
        data = {'ip': ip}
        return self.post(f'/oapi/v1/devices/{device_id}/dedicated_addresses/ipv4', data=data)

    def unlink_dedicated_ipv4(self, device_id, ip):
        """Unlink dedicated IPv4 from device"""
        return self.delete(f'/oapi/v1/devices/{device_id}/dedicated_addresses/ipv4', params={'ip': ip})

    # Filter lists operations
    def list_filter_lists(self):
        """Get filter lists"""
        return self.get('/oapi/v1/filter_lists')

    # Account operations
    def get_account_limits(self):
        """Get account limits"""
        return self.get('/oapi/v1/account/limits')

    # Web services operations
    def list_web_services(self):
        """List web services"""
        return self.get('/oapi/v1/web_services')


def adguard_dns_argument_spec():
    """
    Return common argument spec for AdGuard DNS modules
    """
    return dict(
        api_key=dict(
            type='str',
            required=True,
            no_log=True,
            fallback=(('env', ['ADGUARD_API_KEY']),)
        ),
        api_url=dict(
            type='str',
            default='https://api.adguard-dns.io',
            fallback=(('env', ['ADGUARD_API_URL']),)
        ),
        validate_certs=dict(
            type='bool',
            default=True
        )
    )
