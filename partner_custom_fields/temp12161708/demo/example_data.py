# -*- coding: utf-8 -*-
"""Add example data for selection options"""
from odoo import api, SUPERUSER_ID
import logging

_logger = logging.getLogger(__name__)


def post_init_hook(cr, registry):
    """Add example data after module installation"""
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    # Add example data for store type trend options
    store_type_trend_options = [
        {'name': '线上商城', 'description': '主要通过在线平台销售'},
        {'name': '实体店铺', 'description': '传统实体店销售模式'},
        {'name': '混合模式', 'description': '线上线下结合的销售模式'},
        {'name': '快闪店', 'description': '短期临时开设的店铺'},
    ]
    
    # Check if store type trend options exist, if not create them
    if not env['store.type.trend.option'].search([]):
        for option in store_type_trend_options:
            env['store.type.trend.option'].create(option)
        _logger.info('Created example store type trend options')
    
    # Add example data for decides spec options
    decides_spec_options = [
        {'name': '业主', 'description': '企业所有者做最终决定'},
        {'name': '采购经理', 'description': '采购部门负责人做决定'},
        {'name': '技术部门', 'description': '技术团队负责规格制定'},
        {'name': '跨部门决策', 'description': '多个部门共同决定'},
    ]
    
    # Check if decides spec options exist, if not create them
    if not env['decides.spec.option'].search([]):
        for option in decides_spec_options:
            env['decides.spec.option'].create(option)
        _logger.info('Created example decides spec options')


if __name__ == "__main__":
    # This section is for manual testing only
    import sys
    import os
    
    # Add the Odoo directory to the Python path
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    
    from odoo import tools
    tools.config.parse_config(['--addons-path', os.path.dirname(os.path.dirname(os.path.abspath(__file__)))])
    
    # Get a database cursor
    cr = tools.config['db_name'] and tools.db.connect(tools.config['db_name'])
    if cr:
        registry = tools.registry(tools.config['db_name'])
        post_init_hook(cr, registry)
        cr.close()