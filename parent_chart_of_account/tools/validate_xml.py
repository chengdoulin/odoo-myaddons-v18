#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
XML Validation Tool

This script validates the XML data file for syntax errors.
"""

import xml.etree.ElementTree as ET
import sys


def validate_xml_file(xml_file_path):
    """Validate XML file for syntax errors"""
    
    print(f"🔍 Validating XML file: {xml_file_path}")
    
    try:
        # Parse the XML file
        tree = ET.parse(xml_file_path)
        root = tree.getroot()
        
        print("✅ XML syntax is valid")
        
        # Count records
        records = root.findall('.//record[@model="account.account"]')
        print(f"📊 Found {len(records)} account records")
        
        # Check for duplicate IDs
        ids = []
        duplicates = []
        for record in records:
            record_id = record.get('id')
            if record_id in ids:
                duplicates.append(record_id)
            else:
                ids.append(record_id)
        
        if duplicates:
            print(f"⚠️  Found {len(duplicates)} duplicate IDs: {duplicates[:5]}...")
        else:
            print("✅ No duplicate record IDs found")
        
        # Check for parent references
        parent_refs = 0
        for record in records:
            parent_field = record.find('.//field[@name="parent_id"]')
            if parent_field is not None:
                parent_refs += 1
        
        print(f"🔗 Found {parent_refs} parent-child relationships")
        
        return True
        
    except ET.ParseError as e:
        print(f"❌ XML syntax error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error validating XML: {e}")
        return False


def main():
    """Main function"""
    if len(sys.argv) < 2:
        xml_file = 'myaddons/parent_chart_of_account/data/chart_of_accounts_data.xml'
    else:
        xml_file = sys.argv[1]
    
    success = validate_xml_file(xml_file)
    
    if success:
        print("\n🎉 XML validation passed!")
        print("The file is ready for Odoo installation.")
    else:
        print("\n❌ XML validation failed!")
        print("Please fix the errors before installing the module.")


if __name__ == '__main__':
    main()