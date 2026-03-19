{
    'name': 'Partner Sequence Buttons',
    'version': '18.0.2.1.0',
    'summary': 'Add sequence generation buttons for customers and vendors',
    'description': """
    This module adds manual sequence generation buttons for customers and vendors.
    - Generate customer codes with C prefix
    - Generate vendor codes based on vendor type:
      * Company vendors: S prefix + 4 digits (S0001, S0002...)
      * Individual vendors: SP prefix + 3 digits (SP001, SP002...)
    - Auto-populate reference field
    """,
    'category': 'Contacts',
    'author': 'sander lin',
    'https://www.kian.com.cn'
    'license': 'LGPL-3',
    'depends': ['base', 'contacts', 'partner_stage'],
    'data': [
        'data/sequence_data.xml',
        'views/partner_views.xml',
    ],
    'installable': True,
    'auto_install': False,
}