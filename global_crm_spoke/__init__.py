# -*- coding: utf-8 -*-
"""
Global CRM Spoke Module
Provides data synchronization from central hub to branch office servers.
"""

from . import models
from .hooks import pre_init_hook, post_init_hook
