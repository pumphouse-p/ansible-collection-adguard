#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2026 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import json
from ansible.module_utils.urls import open_url
from ansible.module_utils.six.moves.urllib.error import HTTPError, URLError
from ansible.module_utils.six.moves.urllib.parse import urlencode
import base64


class AdGuardHomeAPI:
    """
    AdGuard Home API client for Ansible modules
    """

    def __init__(self, module):
        """
        Initialize AdGuard Home API client
        :param module: Ansible module object
        """
        self.module = module
        self.username = module.params.get('username')
        self.password = module.params.get('password')
        self.url = module.params.get('url', 'http://localhost:3000')
        self.validate_certs = module.params.get('validate_certs', True)

        # Remove trailing slash from URL
        self.url = self.url.rstrip('/')

        if not self.username or not self.password:
            self.module.fail_json(msg='username and password are required')

        # Create basic auth header
        credentials = f"{self.username}:{self.password}"
        encoded_credentials = base64.b64encode(credentials.encode('utf-8')).decode('utf-8')
        self.auth_header = f"Basic {encoded_credentials}"

    def _make_request(self, method, endpoint, data=None, params=None):
        """
        Make HTTP request to AdGuard Home API
        :param method: HTTP method (GET, POST, PUT, DELETE)
        :param endpoint: API endpoint
        :param data: Request body data (for POST/PUT)
        :param params: Query parameters
        :return: Response data
        """
        url = f"{self.url}{endpoint}"

        # Add query parameters
        if params:
            query_string = urlencode({k: v for k, v in params.items() if v is not None})
            if query_string:
                url = f"{url}?{query_string}"

        headers = {
            'Authorization': self.auth_header,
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

    # Status and info operations
    def get_status(self):
        """Get AdGuard Home status"""
        return self.get('/control/status')

    # Client operations
    def list_clients(self):
        """List all clients"""
        result = self.get('/control/clients')
        return result.get('clients', []) if result else []

    def add_client(self, client_data):
        """Add a new client"""
        return self.post('/control/clients/add', data=client_data)

    def update_client(self, client_data):
        """Update existing client"""
        return self.post('/control/clients/update', data=client_data)

    def delete_client(self, name):
        """Delete client"""
        return self.post('/control/clients/delete', data={'name': name})

    # Filtering operations
    def get_filtering_status(self):
        """Get filtering status"""
        return self.get('/control/filtering/status')

    def set_filtering_status(self, enabled):
        """Enable or disable filtering"""
        return self.post('/control/filtering/config', data={'enabled': enabled})

    def get_filtering_rules(self):
        """Get user filtering rules"""
        result = self.get('/control/filtering/status')
        return result.get('user_rules', []) if result else []

    def set_filtering_rules(self, rules):
        """Set user filtering rules"""
        rules_text = '\n'.join(rules) if isinstance(rules, list) else rules
        return self.post('/control/filtering/set_rules', data={'rules': rules_text})

    def refresh_filters(self):
        """Refresh filter lists"""
        return self.post('/control/filtering/refresh', data={'whitelist': False})

    # Parental control operations
    def get_parental_status(self):
        """Get parental control status"""
        return self.get('/control/parental/status')

    def set_parental_status(self, enabled):
        """Enable or disable parental control"""
        return self.post('/control/parental/enable', data={'enabled': enabled})

    # Safe browsing operations
    def get_safebrowsing_status(self):
        """Get safe browsing status"""
        return self.get('/control/safebrowsing/status')

    def set_safebrowsing_status(self, enabled):
        """Enable or disable safe browsing"""
        return self.post('/control/safebrowsing/enable', data={'enabled': enabled})

    # Safe search operations
    def get_safesearch_status(self):
        """Get safe search status"""
        return self.get('/control/safesearch/status')

    def set_safesearch_status(self, enabled):
        """Enable or disable safe search"""
        return self.post('/control/safesearch/enable', data={'enabled': enabled})

    # DNS rewrite operations
    def list_rewrites(self):
        """List DNS rewrites"""
        result = self.get('/control/rewrite/list')
        return result if isinstance(result, list) else []

    def add_rewrite(self, domain, answer):
        """Add DNS rewrite rule"""
        return self.post('/control/rewrite/add', data={'domain': domain, 'answer': answer})

    def delete_rewrite(self, domain, answer):
        """Delete DNS rewrite rule"""
        return self.post('/control/rewrite/delete', data={'domain': domain, 'answer': answer})

    # Statistics operations
    def get_stats(self):
        """Get statistics"""
        return self.get('/control/stats')

    def reset_stats(self):
        """Reset statistics"""
        return self.post('/control/stats_reset')

    def get_stats_config(self):
        """Get statistics configuration"""
        return self.get('/control/stats_info')

    def set_stats_config(self, interval):
        """Set statistics interval"""
        return self.post('/control/stats_config', data={'interval': interval})

    # Query log operations
    def get_query_log(self, older_than=None):
        """Get query log"""
        params = {}
        if older_than:
            params['older_than'] = older_than
        return self.get('/control/querylog', params=params)

    def clear_query_log(self):
        """Clear query log"""
        return self.post('/control/querylog_clear')

    def get_query_log_config(self):
        """Get query log configuration"""
        return self.get('/control/querylog_info')

    def set_query_log_config(self, enabled, interval=None):
        """Set query log configuration"""
        data = {'enabled': enabled}
        if interval is not None:
            data['interval'] = interval
        return self.post('/control/querylog_config', data=data)

    # DNS configuration operations
    def get_dns_info(self):
        """Get DNS configuration"""
        return self.get('/control/dns_info')

    def set_dns_config(self, config):
        """Set DNS configuration"""
        return self.post('/control/dns_config', data=config)


def adguard_home_argument_spec():
    """
    Return common argument spec for AdGuard Home modules
    """
    return dict(
        username=dict(
            type='str',
            required=True,
            fallback=(('env', ['ADGUARD_USERNAME']),)
        ),
        password=dict(
            type='str',
            required=True,
            no_log=True,
            fallback=(('env', ['ADGUARD_PASSWORD']),)
        ),
        url=dict(
            type='str',
            default='http://localhost:3000',
            fallback=(('env', ['ADGUARD_URL']),)
        ),
        validate_certs=dict(
            type='bool',
            default=True
        )
    )
