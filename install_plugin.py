#!/usr/bin/env python3
"""
Script to install plugin using /v1/InstallPackage API
"""

import requests
import json
import os

def install_plugin(api_endpoint, plugin_uri, plugin_filename, force=True):
    """
    Install plugin using the /v1/InstallPackage API
    
    Args:
        api_endpoint: Base API endpoint
        plugin_uri: URI of the plugin in MinIO
        plugin_filename: Filename of the plugin
        force: Whether to force installation
    """
    
    url = f"{api_endpoint}/v1/InstallPackage"
    
    payload = {
        "uri": plugin_uri,
        "filename": plugin_filename,
        "force": force
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    try:
        print(f"Installing plugin: {plugin_filename}")
        print(f"From URI: {plugin_uri}")
        print(f"API Endpoint: {url}")
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        print(f"Response Status: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            result = response.json()
            print("Installation successful!")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return result
        else:
            print(f"Installation failed with status {response.status_code}")
            print(f"Response: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"Request failed: {e}")
        return None

def main():
    # Configuration
    api_endpoint = "http://localhost:8000"  # 假设API运行在这个地址
    
    # Math plugin information
    plugin_filename = "hiagent_plugin_maths-0.2.1-py3-none-any.whl"
    
    # Construct MinIO URI based on your setup
    minio_endpoint = "http://10.10.10.224:9000"
    bucket_name = "cozeplugin"
    plugin_uri = f"{minio_endpoint}/{bucket_name}/{plugin_filename}"
    
    print("=== Plugin Installation Test ===")
    print(f"Plugin: {plugin_filename}")
    print(f"URI: {plugin_uri}")
    print()
    
    # Install the plugin
    result = install_plugin(api_endpoint, plugin_uri, plugin_filename)
    
    if result:
        print("\n=== Installation Result ===")
        if result.get('data'):
            plugin_data = result['data']
            print(f"Package Name: {plugin_data.get('name', 'N/A')}")
            print(f"Version: {plugin_data.get('version', 'N/A')}")
            print(f"Plugins: {len(plugin_data.get('plugins', []))}")
            
            for i, plugin in enumerate(plugin_data.get('plugins', [])):
                print(f"\nPlugin {i+1}:")
                print(f"  Name: {plugin.get('name', 'N/A')}")
                print(f"  Category: {plugin.get('category', 'N/A')}")
                print(f"  Description: {plugin.get('description', 'N/A')}")
                print(f"  Tools: {len(plugin.get('tools', {}))}")
                
                for tool_name, tool_info in plugin.get('tools', {}).items():
                    print(f"    - {tool_name}: {tool_info.get('description', 'No description')}")
    else:
        print("\nInstallation failed!")

if __name__ == "__main__":
    main()