#!/usr/bin/env python3
"""
Schema validation script to ensure the OpenAPI schema is properly formatted.
"""

import yaml
import json

def validate_openapi_schema():
    """Validate the OpenAPI schema file."""
    try:
        with open('action_group_schema.yaml', 'r') as f:
            schema = yaml.safe_load(f)
        
        print("✓ YAML syntax is valid")
        
        # Check required OpenAPI fields
        required_fields = ['openapi', 'info', 'paths']
        for field in required_fields:
            if field not in schema:
                print(f"✗ Missing required field: {field}")
                return False
            else:
                print(f"✓ Found required field: {field}")
        
        # Check info section
        if 'title' not in schema['info']:
            print("✗ Missing title in info section")
            return False
        print(f"✓ API Title: {schema['info']['title']}")
        
        # Check paths
        if not schema['paths']:
            print("✗ No paths defined")
            return False
        
        for path, methods in schema['paths'].items():
            print(f"✓ Path: {path}")
            for method, details in methods.items():
                print(f"  ✓ Method: {method.upper()}")
                if 'operationId' in details:
                    print(f"    ✓ Operation ID: {details['operationId']}")
                else:
                    print(f"    ⚠ Missing operationId for {method.upper()} {path}")
        
        print("\n✓ Schema validation passed!")
        print("\nSchema content:")
        print(json.dumps(schema, indent=2))
        return True
        
    except yaml.YAMLError as e:
        print(f"✗ YAML parsing error: {e}")
        return False
    except FileNotFoundError:
        print("✗ Schema file 'action_group_schema.yaml' not found")
        return False
    except Exception as e:
        print(f"✗ Validation error: {e}")
        return False

if __name__ == "__main__":
    print("=== OpenAPI Schema Validation ===")
    validate_openapi_schema()