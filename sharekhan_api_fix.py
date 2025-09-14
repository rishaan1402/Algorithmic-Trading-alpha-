#!/usr/bin/env python3
"""
Sharekhan API Authentication Fix
This script demonstrates the proper way to authenticate with Sharekhan API
"""

import webbrowser
import time
from shareconnect import SharekhanApi
import urllib.parse

def authenticate_sharekhan(api_key, secret_key, customer_id):
    """
    Proper authentication flow for Sharekhan API
    """
    
    print("🔐 SHAREKHAN API AUTHENTICATION")
    print("=" * 50)
    
    try:
        # Step 1: Initialize Sharekhan API
        sharekhan_api = SharekhanApi(
            api_key=api_key,
            secret_key=secret_key,
            customer_id=customer_id
        )
        print("✅ Step 1: API client initialized")
        
        # Step 2: Generate login URL
        login_url = sharekhan_api.get_login_url()
        print(f"\n📋 Step 2: Login URL generated")
        print(f"Login URL: {login_url}")
        
        # Step 3: Open browser for authentication
        print("\n🌐 Step 3: Opening browser for authentication...")
        print("Please complete the login process in your browser")
        webbrowser.open(login_url)
        
        # Step 4: Get request token from user
        print("\n🔑 Step 4: After login, you'll be redirected to a URL")
        print("The URL will look like: http://yourapp.com?request_token=xxx")
        print("\nPlease enter the COMPLETE redirect URL you see after login:")
        
        redirect_url = input("Paste redirect URL here: ").strip()
        
        # Extract request token from URL
        parsed_url = urllib.parse.urlparse(redirect_url)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        
        if 'request_token' not in query_params:
            print("❌ Error: No request_token found in URL")
            print("Make sure you copied the complete URL after login")
            return None
        
        request_token = query_params['request_token'][0]
        print(f"\n✅ Request token extracted: {request_token[:10]}...")
        
        # Step 5: Generate access token
        print("\n🔄 Step 5: Generating access token...")
        access_token = sharekhan_api.generate_session(request_token)
        
        if access_token:
            print("✅ Access token generated successfully!")
            
            # Set access token
            sharekhan_api.set_access_token(access_token)
            
            # Test the connection
            print("\n🧪 Testing API connection...")
            
            # Try to get profile info
            try:
                profile = sharekhan_api.get_profile()
                print(f"✅ Connected as: {profile.get('clientName', 'Unknown')}")
                print(f"   Client ID: {profile.get('clientId', 'Unknown')}")
                
                return sharekhan_api, access_token
                
            except Exception as test_error:
                print(f"⚠️ Connection test failed: {str(test_error)}")
                
        else:
            print("❌ Failed to generate access token")
            
    except Exception as e:
        print(f"\n❌ Authentication error: {str(e)}")
        print("\nCommon issues:")
        print("1. Invalid API credentials")
        print("2. API key not activated")
        print("3. Network connectivity issues")
        print("4. WebSocket handshake errors")
        
    return None


def test_live_data(sharekhan_api):
    """
    Test live data feed from Sharekhan
    """
    
    print("\n📊 TESTING LIVE DATA FEED")
    print("=" * 50)
    
    test_symbols = [
        {'exchange': 'NSE', 'scrip_code': 'NIFTY 50'},
        {'exchange': 'NSE', 'scrip_code': 'RELIANCE'},
        {'exchange': 'NSE', 'scrip_code': 'TCS'}
    ]
    
    for symbol in test_symbols:
        try:
            quote = sharekhan_api.get_quote(
                exchange=symbol['exchange'],
                scrip_code=symbol['scrip_code']
            )
            
            if quote:
                print(f"\n{symbol['scrip_code']}:")
                print(f"   LTP: ₹{quote.get('ltp', 'N/A')}")
                print(f"   Change: {quote.get('change', 'N/A')} ({quote.get('change_percent', 'N/A')}%)")
                print(f"   Volume: {quote.get('volume', 'N/A')}")
            else:
                print(f"\n❌ No data for {symbol['scrip_code']}")
                
        except Exception as e:
            print(f"\n❌ Error fetching {symbol['scrip_code']}: {str(e)}")


def main():
    """
    Main function to test Sharekhan API
    """
    
    # Your Sharekhan API credentials
    api_key = "LtiPbocpMs07047wV9T5Dm84lHYE4CpK"
    secret_key = "0S3MtbUK98QhoYZknTHaUYrHdtQvMRJf"
    customer_id = "05373274"
    
    print("🚀 SHAREKHAN API CONNECTION TEST")
    print("=" * 70)
    print(f"API Key: {api_key}")
    print(f"Customer ID: {customer_id}")
    print("\n⚠️ Note: This requires manual login through browser")
    
    # Authenticate
    result = authenticate_sharekhan(api_key, secret_key, customer_id)
    
    if result:
        sharekhan_api, access_token = result
        
        print("\n✅ AUTHENTICATION SUCCESSFUL!")
        print(f"Access Token: {access_token[:20]}...")
        
        # Test live data
        test_live_data(sharekhan_api)
        
        print("\n🎯 API is working! You can now:")
        print("1. Fetch live market data")
        print("2. Place orders")
        print("3. Get positions and holdings")
        print("4. Access historical data")
        
        # Save access token for future use
        print(f"\n💾 Save this access token for future sessions:")
        print(f"{access_token}")
        
    else:
        print("\n❌ AUTHENTICATION FAILED")
        print("\nTroubleshooting steps:")
        print("1. Verify your API credentials are correct")
        print("2. Ensure your API key is activated on Sharekhan platform")
        print("3. Check if Sharekhan platform is operational")
        print("4. Try generating a new API key if issues persist")
        print("5. Contact Sharekhan support if problem continues")


if __name__ == "__main__":
    main()
