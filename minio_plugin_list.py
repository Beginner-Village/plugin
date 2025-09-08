#!/usr/bin/env python3
"""
Script to connect to MinIO and retrieve plugin list from cozeplugin bucket
"""

import os
import json
from minio import Minio

def connect_to_minio():
    """Connect to MinIO using environment variables"""
    # MinIO configuration from environment
    minio_endpoint = "10.10.10.224:9000"  # MinIO endpoint
    access_key = os.getenv("MINIO_ROOT_USER", "minioadmin")
    secret_key = os.getenv("MINIO_ROOT_PASSWORD", "minioadmin123")
    bucket_name = os.getenv("STORAGE_BUCKET", "cozeplugin")
    
    # Create MinIO client
    client = Minio(
        minio_endpoint,
        access_key=access_key,
        secret_key=secret_key,
        secure=False  # HTTP connection
    )
    
    return client, bucket_name

def list_plugins(client, bucket_name):
    """List all objects in the cozeplugin bucket"""
    try:
        # Check if bucket exists
        if not client.bucket_exists(bucket_name):
            print(f"Bucket '{bucket_name}' does not exist!")
            return []
        
        # List all objects in the bucket
        objects = client.list_objects(bucket_name, recursive=True)
        plugins = []
        
        for obj in objects:
            plugins.append({
                "object_name": obj.object_name,
                "size": obj.size,
                "last_modified": obj.last_modified.isoformat() if obj.last_modified else None,
                "etag": obj.etag
            })
        
        return plugins
        
    except Exception as e:
        print(f"Error listing objects: {e}")
        return []

def main():
    # Connect to MinIO
    client, bucket_name = connect_to_minio()
    
    print(f"Connecting to MinIO bucket: {bucket_name}")
    
    # List all plugins
    plugins = list_plugins(client, bucket_name)
    
    if plugins:
        print(f"Found {len(plugins)} objects in bucket:")
        for plugin in plugins:
            print(f"  - {plugin['object_name']} ({plugin['size']} bytes)")
        
        # Save to JSON file for later use
        with open('plugin_list.json', 'w') as f:
            json.dump(plugins, f, indent=2)
        print("\nPlugin list saved to plugin_list.json")
        
        # Look for calculator plugins
        calculator_plugins = [p for p in plugins if 'calculator' in p['object_name'].lower() or 'calc' in p['object_name'].lower()]
        if calculator_plugins:
            print(f"\nFound {len(calculator_plugins)} calculator-related plugins:")
            for calc_plugin in calculator_plugins:
                print(f"  - {calc_plugin['object_name']}")
        else:
            print("\nNo calculator plugins found with 'calculator' or 'calc' in filename")
        
    else:
        print("No plugins found in bucket")

if __name__ == "__main__":
    main()