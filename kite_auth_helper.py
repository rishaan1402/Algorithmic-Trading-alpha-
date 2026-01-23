#!/usr/bin/env python3
"""
Kite Authentication Helper - Makes it easier to get access tokens
"""

import sys
import re
from urllib.parse import urlparse, parse_qs
from dotenv import load_dotenv
from kite_client import KiteClient
import os

def extract_token_from_url(url):
    """Extract request_token from redirect URL"""
    try:
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        if 'request_token' in params:
            return params['request_token'][0]
    except:
        pass
    return None

def update_env_token(access_token):
    """Update KITE_ACCESS_TOKEN in .env file"""
    env_path = ".env"
    if not os.path.exists(env_path):
        print(f"❌ .env file not found")
        return False
    
    with open(env_path, "r") as f:
        content = f.read()
    
    # Update or add token
    if "KITE_ACCESS_TOKEN=" in content:
        content = re.sub(r'KITE_ACCESS_TOKEN=.*', f'KITE_ACCESS_TOKEN={access_token}', content)
    else:
        content += f'\nKITE_ACCESS_TOKEN={access_token}\n'
    
    with open(env_path, "w") as f:
        f.write(content)
    
    return True

def main():
    load_dotenv()
    
    print("="*80)
    print("KITE AUTHENTICATION HELPER")
    print("="*80)
    print()
    
    # Check if redirect URL matches Kite app settings
    redirect_url = os.getenv("KITE_REDIRECT_URL", "http://127.0.0.1:8000")
    print(f"📋 Your redirect URL: {redirect_url}")
    print()
    print("⚠️  IMPORTANT: Make sure this EXACT URL is configured in your Kite app settings!")
    print("   Go to: https://kite.trade/apps/ → Your App → Edit → Redirect URL")
    print()
    
    client = KiteClient.from_env()
    login_url = client.login_url()
    
    print("="*80)
    print("STEP 1: Open this URL in your browser:")
    print("="*80)
    print(login_url)
    print()
    print("="*80)
    print("STEP 2: After login, you'll be redirected")
    print("="*80)
    print("You have TWO options:")
    print()
    print("OPTION A: Copy the COMPLETE redirect URL from your browser's address bar")
    print("   (Even if the page shows an error, the URL contains the token)")
    print()
    print("OPTION B: Just copy the request_token value from the URL")
    print()
    print("="*80)
    
    # Get input
    user_input = input("\nPaste the redirect URL or request_token here: ").strip()
    
    if not user_input:
        print("❌ No input provided")
        return 1
    
    # Try to extract token from URL
    request_token = extract_token_from_url(user_input)
    if not request_token:
        # Assume it's just the token
        request_token = user_input
    
    print(f"\n🔑 Using request_token: {request_token[:20]}...")
    print("\n🔄 Generating access token...")
    
    try:
        access_token = client.generate_session(request_token)
        print(f"✅ Access token generated: {access_token[:30]}...")
        
        if update_env_token(access_token):
            print("✅ Token saved to .env file!")
            print("\n🎉 You're all set! You can now run paper trading.")
        else:
            print("\n⚠️  Token generated but couldn't update .env")
            print("Please manually add to .env:")
            print(f"KITE_ACCESS_TOKEN={access_token}")
        
        return 0
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nPossible issues:")
        print("1. Request token expired (tokens expire quickly)")
        print("2. Redirect URL mismatch (check Kite app settings)")
        print("3. Invalid request token")
        return 1

if __name__ == "__main__":
    sys.exit(main())
