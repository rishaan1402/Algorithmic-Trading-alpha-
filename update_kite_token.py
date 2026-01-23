#!/usr/bin/env python3
"""
Helper script to update Kite access token in .env file.
"""

import os
import re
from dotenv import load_dotenv
from kite_client import KiteClient

def update_env_file(access_token: str):
    """Update KITE_ACCESS_TOKEN in .env file."""
    env_path = ".env"
    
    if not os.path.exists(env_path):
        print(f"❌ .env file not found at {env_path}")
        return False
    
    # Read current .env
    with open(env_path, "r") as f:
        content = f.read()
    
    # Update or add KITE_ACCESS_TOKEN
    if "KITE_ACCESS_TOKEN" in content:
        # Replace existing token
        pattern = r'KITE_ACCESS_TOKEN=.*'
        new_line = f'KITE_ACCESS_TOKEN={access_token}'
        content = re.sub(pattern, new_line, content)
    else:
        # Append new token
        content += f'\nKITE_ACCESS_TOKEN={access_token}\n'
    
    # Write back
    with open(env_path, "w") as f:
        f.write(content)
    
    print(f"✅ Updated KITE_ACCESS_TOKEN in {env_path}")
    return True

def main():
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python update_kite_token.py <request_token>")
        print("\nTo get request_token:")
        print("1. Run: python kite_auth_cli.py")
        print("2. Open the URL in browser and login")
        print("3. Copy request_token from redirect URL")
        print("4. Run: python update_kite_token.py <request_token>")
        return 1
    
    request_token = sys.argv[1]
    
    load_dotenv()
    client = KiteClient.from_env()
    
    try:
        access_token = client.generate_session(request_token)
        print(f"✅ Generated new access token: {access_token[:20]}...")
        
        if update_env_file(access_token):
            print("\n🎉 Token updated successfully!")
            print("You can now run paper trading with:")
            print("  python run_options_enhanced_real_prices.py --mode paper --ticker 'NIFTY 50'")
        else:
            print("\n⚠️  Token generated but .env update failed. Please manually add:")
            print(f"   KITE_ACCESS_TOKEN={access_token}")
        
        return 0
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
