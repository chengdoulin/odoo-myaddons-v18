#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Command-line test script for CRM Hub connection.

This script can be run independently of Odoo to test connectivity
to the central hub server before full module installation.

Usage:
    python test_sync_connection.py \\
        --url https://crm-hub.example.com \\
        --db odoo_production \\
        --username crm_sync_bot \\
        --api-key your_api_key_here

Requirements:
    - Python 3.6+
    - Standard library only (no external dependencies)
"""

import argparse
import ssl
import sys
import xmlrpc.client
from pprint import pprint


def test_connection(url: str, db_name: str, username: str, api_key: str) -> bool:
    """
    Test connection to CRM hub server.
    
    Args:
        url: Hub server URL (must be HTTPS)
        db_name: Database name
        username: Username for authentication
        api_key: API key for authentication
        
    Returns:
        True if connection successful, False otherwise
    """
    print(f"\n{'='*60}")
    print(f"Testing Connection to CRM Hub")
    print(f"{'='*60}\n")
    
    # Validate URL
    if not (url.startswith('https://') or url.startswith('http://')):
        print("❌ Error: URL must start with http:// or https://")
        return False
    
    # Check if using HTTP
    is_https = url.startswith('https://')
    if not is_https:
        print("⚠️  WARNING: Using insecure HTTP connection. Use HTTPS in production!\n")
    
    print(f"Hub URL: {url}")
    print(f"Database: {db_name}")
    print(f"Username: {username}")
    print(f"API Key: {'*' * (len(api_key) - 4) + api_key[-4:]}\n")
    
    try:
        # Step 1: Create SSL context (only for HTTPS)
        if is_https:
            print("Step 1: Creating SSL context...")
            context = ssl.create_default_context()
            print("✅ SSL context created\n")
        else:
            print("Step 1: Using HTTP (no SSL)...")
            context = None
            print("✅ HTTP mode enabled\n")
        
        # Step 2: Connect to common endpoint
        print("Step 2: Connecting to authentication endpoint...")
        common_kwargs = {'timeout': 30}
        if context:
            common_kwargs['context'] = context
            
        common = xmlrpc.client.ServerProxy(
            f'{url}/xmlrpc/2/common',
            **common_kwargs
        )
        print("✅ Connected to /xmlrpc/2/common\n")
        
        # Step 3: Authenticate
        print(f"Step 3: Authenticating as '{username}'...")
        uid = common.authenticate(db_name, username, api_key, {})
        
        if not uid:
            print("❌ Authentication failed: Invalid credentials")
            return False
        
        print(f"✅ Authentication successful (UID: {uid})\n")
        
        # Step 4: Connect to object endpoint
        print("Step 4: Connecting to data endpoint...")
        models_kwargs = {'timeout': 60}
        if context:
            models_kwargs['context'] = context
            
        models = xmlrpc.client.ServerProxy(
            f'{url}/xmlrpc/2/object',
            **models_kwargs
        )
        print("✅ Connected to /xmlrpc/2/object\n")
        
        # Step 5: Query validated partners
        print("Step 5: Querying validated partners...")
        partners = models.execute_kw(
            db_name, uid, api_key,
            'res.partner', 'search_read',
            [[('validated', '=', True)]],
            {
                'fields': ['id', 'name', 'vat', 'phone', 'email'],
                'limit': 5
            }
        )
        
        print(f"✅ Retrieved {len(partners)} partners (showing first 5):\n")
        
        if partners:
            for i, partner in enumerate(partners, 1):
                print(f"Partner {i}:")
                print(f"  ID: {partner['id']}")
                print(f"  Name: {partner['name']}")
                print(f"  VAT: {partner.get('vat', 'N/A')}")
                print(f"  Phone: {partner.get('phone', 'N/A')}")
                print(f"  Email: {partner.get('email', 'N/A')}")
                print()
        else:
            print("  (No approved partners found)")
        
        # Step 6: Test partner count
        print("Step 6: Counting total validated partners...")
        count = models.execute_kw(
            db_name, uid, api_key,
            'res.partner', 'search_count',
            [[('validated', '=', True)]]
        )
        print(f"✅ Total validated partners: {count}\n")
        
        # Success summary
        print(f"{'='*60}")
        print("✅ CONNECTION TEST SUCCESSFUL")
        print(f"{'='*60}\n")
        print("Summary:")
        print(f"  - Authentication: ✅ Success")
        print(f"  - Data Access: ✅ Success")
        print(f"  - Validated Partners: {count}")
        print(f"\nYou can now use these credentials in the Spoke module configuration.\n")
        
        return True
        
    except xmlrpc.client.Fault as e:
        print(f"\n❌ XML-RPC Fault: {e.faultCode} - {e.faultString}")
        return False
    except ConnectionError as e:
        print(f"\n❌ Connection Error: {str(e)}")
        print("   Check that the hub server is running and accessible.")
        return False
    except ssl.SSLError as e:
        print(f"\n❌ SSL Error: {str(e)}")
        print("   Check that the SSL certificate is valid.")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected Error: {type(e).__name__}: {str(e)}")
        return False


def main():
    """Main entry point for the test script."""
    parser = argparse.ArgumentParser(
        description='Test connection to CRM Hub server',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python test_sync_connection.py \\
      --url https://crm-hub.example.com \\
      --db odoo_production \\
      --username crm_sync_bot \\
      --api-key abc123xyz789

  python test_sync_connection.py \\
      --url https://192.168.1.100 \\
      --db test_db \\
      --username crm_sync_bot \\
      --api-key your_key_here
        '''
    )
    
    parser.add_argument(
        '--url',
        required=True,
        help='Hub server URL (http:// or https://)'
    )
    
    parser.add_argument(
        '--db',
        required=True,
        help='Database name on the hub server'
    )
    
    parser.add_argument(
        '--username',
        required=True,
        help='Username for authentication (typically crm_sync_bot)'
    )
    
    parser.add_argument(
        '--api-key',
        required=True,
        help='API key for authentication'
    )
    
    args = parser.parse_args()
    
    # Run test
    success = test_connection(args.url, args.db, args.username, args.api_key)
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
