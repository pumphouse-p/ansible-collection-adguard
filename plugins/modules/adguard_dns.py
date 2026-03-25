#!/usr/bin/python
# -*- coding: utf-8 -*-

# Copyright (c) 2023 Devin Parrish <me@devinforyou.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = r'''
---
module: adguard_dns
author:
  - Devin Parrish (@pumphouse-p)
requirements:
  - python >= 2.6
short_description: Manage Adguard DNS records
description:
  - "Manages DNS records via the Adguard Home API, see the docs: U(https://github.com/AdguardTeam/AdGuardHome/blob/master/openapi/openapi.yaml)."
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none
options:
  username:
    description:
      - Adguard username.
      - Required for basic authentication with the API.
      - Can be specified in E(ADGUARD_USERNAME) environment variable.
    type: str
    required: true
  password:
    description:
      - Adguard user password.
      - Required for basic authentication with the API.
      - Can be specified in E(ADGUARD_PASSWORD) environment variable.
    type: str
    required: true
'''