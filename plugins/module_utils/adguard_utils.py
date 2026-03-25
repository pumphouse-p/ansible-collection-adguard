#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2023 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function

import requests

__metaclass__ = type

import json

class AdguardModule(object):
    """
    Initialize connection to Adguard
    :params module (obj): Ansible Module object
    :params endpoint (str): Endpoint login to follow
    """

    def __init__(self, module, endpoint):
        self.module = module
        self.state = self.module.params["state"]
        self.check_mode = self.module.check_mode
        self.endpoint = endpoint

        url = self.module.params["url"]
        username = self.module.params["username"]
        password = self.module.params["password"]
        ssl_verify = self.module.params["ssl_verify"]

    def _connect_adguard_api(self, url, username, password, ssl_verify):
        try:
            session = requests.Session()
            session.verify = ssl_verify
        except Exception:
            self.module.fail_json(
                msg="Failed to establish connection to Adguard API"
            )
        return session
        
    def _handle_errors(self, msg):
        """
        Return a message and changed = False
        :params msg (str): Message indicating why there is no change
        """
        if msg:
            self.module.fail_json(msg=msg, changed=False)

    