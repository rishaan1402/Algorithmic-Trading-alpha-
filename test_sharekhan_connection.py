#!/usr/bin/env python3
"""
Simple Sharekhan API Connection Test
"""

import sys
import json

print("🔍 SHAREKHAN API DIAGNOSTIC TEST")
print("=" * 50)

# Test 1: Check if shareconnect module is installed
try:
    import shareconnect
    print("✅ Test 1: shareconnect module is installed")
    print(f"   Version: {shareconnect.__version__ if hasattr(shareconnect, '__version__') else 'Unknown'}")
except ImportError as e:
    print("❌ Test 1: shareconnect module NOT installed")
    print(f"   Error: {e}")
    sys.exit(1)

# Test 2: Import SharekhanApi class
try:
    from shareconnect import SharekhanApi
    print("✅ Test 2: SharekhanApi class imported successfully")
except ImportError as e:
    print("❌ Test 2: Cannot import SharekhanApi")
    print(f"   Error: {e}")
    sys.exit(1)

# Test 3: Create API instance
api_key = "LtiPbocpMs07047wV9T5Dm84lHYE4CpK"
secret_key = "0S3MtbUK98QhoYZknTHaUYrHdtQvMRJf"
customer_id = "05373274"

try:
    sharekhan_api = SharekhanApi(
        api_key=api_key,
        secret_key=secret_key,
        customer_id=customer_id
    )
    print("✅ Test 3: SharekhanApi instance created")
except Exception as e:
    print("❌ Test 3: Failed to create SharekhanApi instance")
    print(f"   Error: {e}")
    sys.exit(1)

# Test 4: Generate login URL
try:
    login_url = sharekhan_api.get_login_url()
    print("✅ Test 4: Login URL generated")
    print(f"   URL: {login_url}")
except Exception as e:
    print("❌ Test 4: Failed to generate login URL")
    print(f"   Error: {e}")

# Test 5: Check available methods
print("\n📋 Available SharekhanApi methods:")
methods = [method for method in dir(sharekhan_api) if not method.startswith('_')]
for i, method in enumerate(methods[:10], 1):  # Show first 10 methods
    print(f"   {i}. {method}")
if len(methods) > 10:
    print(f"   ... and {len(methods) - 10} more methods")

print("\n🔍 DIAGNOSIS SUMMARY:")
print("=" * 50)

# Check if we're in demo mode
print("\n⚠️ IMPORTANT NOTES:")
print("1. The Sharekhan API requires manual browser authentication")
print("2. You need to:")
print("   a) Open the login URL in a browser")
print("   b) Complete the login with your Sharekhan credentials")
print("   c) Copy the redirect URL with request_token")
print("   d) Exchange request_token for access_token")
print("\n3. The current implementation is using yfinance as fallback")
print("4. This is why you see market data but not actual Sharekhan API calls")

print("\n💡 SOLUTION:")
print("To use actual Sharekhan API instead of simulation:")
print("1. Run: python sharekhan_api_fix.py")
print("2. Follow the authentication steps")
print("3. Save the access token")
print("4. Update the main trading script to use the access token")
