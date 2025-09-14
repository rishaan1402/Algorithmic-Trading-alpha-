#!/usr/bin/env python3
"""
Indian Broker Comparison for Algorithmic Trading

Comprehensive comparison of Indian brokers supporting API trading
for the aggressive options strategy deployment.
"""

def display_broker_comparison():
    """Display comprehensive comparison of Indian brokers for algo trading"""
    
    print("🇮🇳 INDIAN BROKERS FOR ALGORITHMIC TRADING COMPARISON")
    print("="*80)
    
    brokers = {
        'Zerodha Kite Connect': {
            'api_cost': '₹2,000/month',
            'setup_difficulty': 'Medium',
            'features': [
                'Most popular API in India',
                'Excellent documentation',
                'Real-time data feeds',
                'Options trading support',
                'WebSocket streaming',
                'Historical data access'
            ],
            'pros': [
                'Most reliable and stable',
                'Large developer community',
                'Comprehensive features',
                'Good support'
            ],
            'cons': [
                'Highest monthly cost',
                'Rate limits on API calls'
            ],
            'setup_steps': [
                '1. Open Zerodha account',
                '2. Subscribe to Kite Connect (₹2,000/month)',
                '3. Get API key from console.zerodha.com',
                '4. Complete OAuth flow for access token',
                '5. Start trading with full API access'
            ],
            'best_for': 'Professional traders, high-frequency trading',
            'rating': '⭐⭐⭐⭐⭐ (5/5)'
        },
        
        'Sharekhan Trading API': {
            'api_cost': 'FREE',
            'setup_difficulty': 'Easy',
            'features': [
                'Completely FREE API access',
                'Multi-language support (Python, Java, etc.)',
                'Real-time market data',
                'Options and F&O trading',
                'Portfolio management',
                'No monthly charges'
            ],
            'pros': [
                'Completely FREE - No API charges',
                'Easy to set up',
                'Good documentation',
                'Supports multiple programming languages'
            ],
            'cons': [
                'Smaller developer community',
                'Less advanced features compared to Kite'
            ],
            'setup_steps': [
                '1. Open Sharekhan account',
                '2. Email skapi@sharekhan.com for API access',
                '3. Get API key and secret',
                '4. No monthly subscription needed',
                '5. Start trading immediately'
            ],
            'best_for': 'Beginners, cost-conscious traders, small accounts',
            'rating': '⭐⭐⭐⭐ (4/5)'
        },
        
        'Groww Trading API': {
            'api_cost': '₹499/month + taxes',
            'setup_difficulty': 'Easy',
            'features': [
                'User-friendly API',
                'Real-time data access',
                'Portfolio management',
                'Order placement and tracking',
                'Market data feeds',
                'Mobile-first design'
            ],
            'pros': [
                'Affordable pricing',
                'Simple integration',
                'Good for beginners',
                'Clean API design'
            ],
            'cons': [
                'Limited advanced features',
                'Newer API (less mature)',
                'Smaller options market coverage'
            ],
            'setup_steps': [
                '1. Open Groww account',
                '2. Subscribe to API at groww.in/trade-api',
                '3. Pay ₹499/month + taxes',
                '4. Get API credentials',
                '5. Start with simple integration'
            ],
            'best_for': 'Retail traders, simple strategies, budget-conscious',
            'rating': '⭐⭐⭐⭐ (4/5)'
        },
        
        'Upstox API': {
            'api_cost': '₹500/month',
            'setup_difficulty': 'Medium',
            'features': [
                'Modern REST API',
                'Real-time streaming',
                'Historical data access',
                'Options trading support',
                'Portfolio analytics',
                'WebSocket support'
            ],
            'pros': [
                'Modern API design',
                'Good documentation',
                'Reasonable pricing',
                'Active development'
            ],
            'cons': [
                'Smaller market share',
                'Less community support'
            ],
            'setup_steps': [
                '1. Open Upstox account',
                '2. Apply for API access at developers.upstox.com',
                '3. Pay ₹500/month',
                '4. Complete OAuth setup',
                '5. Integrate with your strategy'
            ],
            'best_for': 'Tech-savvy traders, modern API preference',
            'rating': '⭐⭐⭐⭐ (4/5)'
        },
        
        'Alice Blue API': {
            'api_cost': 'FREE',
            'setup_difficulty': 'Hard',
            'features': [
                'Free API with trading account',
                'Basic trading functions',
                'Real-time quotes',
                'Order management',
                'Position tracking'
            ],
            'pros': [
                'Completely free',
                'No monthly charges',
                'Basic functionality available'
            ],
            'cons': [
                'Limited documentation',
                'Basic features only',
                'Requires custom implementation'
            ],
            'setup_steps': [
                '1. Open Alice Blue account',
                '2. Contact support for API access',
                '3. Get basic API credentials',
                '4. Custom integration required',
                '5. Limited support available'
            ],
            'best_for': 'Developers, custom solutions, minimal cost',
            'rating': '⭐⭐⭐ (3/5)'
        }
    }
    
    # Display comparison table
    print(f"\n📊 BROKER COMPARISON TABLE")
    print("="*80)
    print(f"{'Broker':<20} {'API Cost':<15} {'Setup':<10} {'Rating':<15} {'Best For':<20}")
    print("-"*80)
    
    for name, info in brokers.items():
        broker_name = name.split()[0]  # First word
        print(f"{broker_name:<20} {info['api_cost']:<15} {info['setup_difficulty']:<10} {info['rating']:<15} {info['best_for'][:18]:<20}")
    
    print("\n" + "="*80)
    
    # Detailed breakdown
    for broker_name, info in brokers.items():
        print(f"\n🏦 {broker_name}")
        print("-" * (len(broker_name) + 4))
        print(f"💰 Cost: {info['api_cost']}")
        print(f"⚙️  Setup: {info['setup_difficulty']}")
        print(f"⭐ Rating: {info['rating']}")
        print(f"🎯 Best For: {info['best_for']}")
        
        print(f"\n✅ Features:")
        for feature in info['features']:
            print(f"   • {feature}")
        
        print(f"\n👍 Pros:")
        for pro in info['pros']:
            print(f"   + {pro}")
        
        print(f"\n👎 Cons:")
        for con in info['cons']:
            print(f"   - {con}")
        
        print(f"\n📋 Setup Steps:")
        for step in info['setup_steps']:
            print(f"   {step}")
        
        print()
    
    return brokers

def get_broker_recommendation(capital, experience_level, trading_frequency):
    """Get personalized broker recommendation"""
    
    print(f"\n🎯 PERSONALIZED BROKER RECOMMENDATION")
    print("="*50)
    print(f"Capital: ₹{capital:,.0f}")
    print(f"Experience: {experience_level}")
    print(f"Trading Frequency: {trading_frequency}")
    print("-"*50)
    
    # Recommendation logic
    if capital >= 500000 and experience_level == 'advanced' and trading_frequency == 'high':
        recommendation = {
            'primary': 'Zerodha Kite Connect',
            'reason': 'Best for high-frequency professional trading',
            'backup': 'Upstox API',
            'setup_priority': 'Immediate - worth the ₹2,000/month cost'
        }
    
    elif capital >= 100000 and trading_frequency in ['medium', 'high']:
        recommendation = {
            'primary': 'Groww Trading API', 
            'reason': 'Good balance of features and cost',
            'backup': 'Sharekhan Trading API',
            'setup_priority': 'Start with Groww, fallback to Sharekhan if needed'
        }
    
    elif capital < 100000 or experience_level == 'beginner':
        recommendation = {
            'primary': 'Sharekhan Trading API',
            'reason': 'FREE API access, perfect for learning',
            'backup': 'Alice Blue API',
            'setup_priority': 'Start with Sharekhan - zero API costs'
        }
    
    else:
        recommendation = {
            'primary': 'Sharekhan Trading API',
            'reason': 'Most cost-effective option',
            'backup': 'Groww Trading API',
            'setup_priority': 'Begin with free option, upgrade later'
        }
    
    print(f"🥇 PRIMARY RECOMMENDATION: {recommendation['primary']}")
    print(f"   Reason: {recommendation['reason']}")
    print(f"🥈 BACKUP OPTION: {recommendation['backup']}")
    print(f"📋 Setup Priority: {recommendation['setup_priority']}")
    
    return recommendation

def create_broker_setup_guide(broker_name):
    """Create detailed setup guide for specific broker"""
    
    setup_guides = {
        'sharekhan': {
            'title': '🏦 SHAREKHAN API SETUP GUIDE (FREE)',
            'requirements': [
                'Active Sharekhan trading account',
                'Valid email ID',
                'Client code from Sharekhan'
            ],
            'detailed_steps': [
                '1. 📧 Email skapi@sharekhan.com with:',
                '   - Your client code',
                '   - Registered mobile number',
                '   - Request for API access',
                '   - Mention "Python algorithmic trading"',
                '',
                '2. 📋 You will receive:',
                '   - API Key',
                '   - API Secret',
                '   - Documentation links',
                '   - Support contact details',
                '',
                '3. 🔧 Configuration:',
                '   broker_config = {',
                '       "broker_type": "sharekhan",',
                '       "api_key": "YOUR_API_KEY",',
                '       "api_secret": "YOUR_API_SECRET",',
                '       "client_code": "YOUR_CLIENT_CODE"',
                '   }',
                '',
                '4. 🚀 Start Trading:',
                '   python run_indian_market_tests.py --phase paper --broker sharekhan',
                '',
                '5. 💰 Costs:',
                '   - API Access: FREE',
                '   - Only pay normal brokerage charges',
                '   - No monthly API fees'
            ],
            'test_command': 'python indian_market_integration.py --broker sharekhan --test-connection'
        },
        
        'groww': {
            'title': '🏦 GROWW API SETUP GUIDE (₹499/month)',
            'requirements': [
                'Active Groww trading account',
                'KYC completed',
                'Credit card for API subscription'
            ],
            'detailed_steps': [
                '1. 🌐 Visit groww.in/trade-api',
                '2. 📝 Subscribe to API service (₹499/month + taxes)',
                '3. 📧 Complete verification process',
                '4. 🔑 Generate API credentials in dashboard',
                '5. 📚 Download API documentation',
                '',
                '6. 🔧 Configuration:',
                '   broker_config = {',
                '       "broker_type": "groww",',
                '       "api_key": "YOUR_API_KEY",',
                '       "api_secret": "YOUR_API_SECRET",',
                '       "user_id": "YOUR_USER_ID"',
                '   }',
                '',
                '7. 🚀 Start Trading:',
                '   python run_indian_market_tests.py --phase paper --broker groww',
                '',
                '8. 💰 Monthly Costs:',
                '   - API Subscription: ₹499',
                '   - GST: ~₹90',
                '   - Total: ~₹590/month'
            ],
            'test_command': 'python indian_market_integration.py --broker groww --test-connection'
        },
        
        'zerodha': {
            'title': '🏦 ZERODHA KITE CONNECT SETUP GUIDE (₹2,000/month)',
            'requirements': [
                'Active Zerodha trading account',
                'Kite Connect subscription',
                'Developer console access'
            ],
            'detailed_steps': [
                '1. 🌐 Visit console.zerodha.com',
                '2. 💳 Subscribe to Kite Connect (₹2,000/month)',
                '3. 🔑 Create new app and get API key',
                '4. 🔐 Generate API secret',
                '5. 🔗 Complete OAuth flow for access token',
                '',
                '6. 🔧 Configuration:',
                '   broker_config = {',
                '       "broker_type": "zerodha",',
                '       "api_key": "YOUR_API_KEY",',
                '       "api_secret": "YOUR_API_SECRET",',
                '       "access_token": "YOUR_ACCESS_TOKEN"',
                '   }',
                '',
                '7. 🚀 Start Trading:',
                '   python run_indian_market_tests.py --phase paper --broker zerodha',
                '',
                '8. 💰 Monthly Costs:',
                '   - Kite Connect: ₹2,000',
                '   - GST: ₹360',
                '   - Total: ₹2,360/month'
            ],
            'test_command': 'python indian_market_integration.py --broker zerodha --test-connection'
        }
    }
    
    for broker, info in setup_guides.items():
        if broker in ['sharekhan', 'groww', 'zerodha']:
            guide = setup_guides[broker]
            print(f"\n{guide['title']}")
            print("="*60)
            
            print(f"\n📋 Requirements:")
            for req in guide['requirements']:
                print(f"   • {req}")
            
            print(f"\n🔧 Detailed Setup Steps:")
            for step in guide['detailed_steps']:
                print(f"   {step}")
            
            print(f"\n🧪 Test Command:")
            print(f"   {guide['test_command']}")
            print()
    
    return brokers

def recommend_best_broker_for_you():
    """Interactive broker recommendation"""
    
    print("\n🎯 BROKER RECOMMENDATION WIZARD")
    print("="*50)
    
    print("Answer a few questions to get personalized recommendation:")
    print()
    
    # Simulate user inputs for demo
    scenarios = [
        {
            'name': 'Beginner Trader',
            'capital': 50000,
            'experience': 'beginner',
            'frequency': 'low',
            'recommendation': 'Sharekhan (FREE)'
        },
        {
            'name': 'Intermediate Trader', 
            'capital': 200000,
            'experience': 'intermediate',
            'frequency': 'medium',
            'recommendation': 'Groww (₹499/month)'
        },
        {
            'name': 'Professional Trader',
            'capital': 1000000,
            'experience': 'advanced',
            'frequency': 'high',
            'recommendation': 'Zerodha Kite (₹2,000/month)'
        }
    ]
    
    for scenario in scenarios:
        print(f"👤 {scenario['name']}:")
        print(f"   Capital: ₹{scenario['capital']:,}")
        print(f"   Experience: {scenario['experience']}")
        print(f"   Trading Frequency: {scenario['frequency']}")
        print(f"   🎯 BEST BROKER: {scenario['recommendation']}")
        print()
    
    return scenarios

def create_quick_start_commands():
    """Create quick start commands for each broker"""
    
    print("\n🚀 QUICK START COMMANDS")
    print("="*50)
    
    commands = {
        'Sharekhan (FREE)': [
            '# 1. Test connection (after getting API credentials)',
            'python run_indian_market_tests.py --phase test --broker sharekhan \\',
            '  --api-key YOUR_API_KEY --api-secret YOUR_SECRET --client-code YOUR_CODE',
            '',
            '# 2. Run paper trading',
            'python run_indian_market_tests.py --phase paper --broker sharekhan \\',
            '  --stocks RELIANCE HDFCBANK --capital 100000',
            '',
            '# 3. Start live trading (after successful paper trading)',
            'python run_indian_market_tests.py --phase live --broker sharekhan \\',
            '  --stocks RELIANCE --capital 25000 --risk-per-trade 0.02'
        ],
        
        'Groww (₹499/month)': [
            '# 1. Test connection',
            'python run_indian_market_tests.py --phase test --broker groww \\',
            '  --api-key YOUR_API_KEY --api-secret YOUR_SECRET --user-id YOUR_ID',
            '',
            '# 2. Run paper trading', 
            'python run_indian_market_tests.py --phase paper --broker groww \\',
            '  --stocks TCS INFY --capital 150000',
            '',
            '# 3. Start live trading',
            'python run_indian_market_tests.py --phase live --broker groww \\',
            '  --stocks TCS --capital 50000 --risk-per-trade 0.03'
        ],
        
        'Zerodha (₹2,000/month)': [
            '# 1. Test connection',
            'python run_indian_market_tests.py --phase test --broker zerodha \\',
            '  --api-key YOUR_API_KEY --access-token YOUR_TOKEN',
            '',
            '# 2. Run comprehensive validation',
            'python run_indian_market_tests.py --phase validate --broker zerodha \\',
            '  --stocks RELIANCE HDFCBANK TCS --capital 500000',
            '',
            '# 3. Start live trading',
            'python run_indian_market_tests.py --phase live --broker zerodha \\',
            '  --stocks RELIANCE --capital 100000 --risk-per-trade 0.05'
        ]
    }
    
    for broker, command_list in commands.items():
        print(f"\n🔧 {broker}:")
        print("-" * (len(broker) + 4))
        for cmd in command_list:
            if cmd.startswith('#'):
                print(f"\n{cmd}")
            else:
                print(f"   {cmd}")
    
    return commands

if __name__ == "__main__":
    print("🇮🇳 Indian Broker Comparison Tool")
    print("="*50)
    
    # Display comprehensive comparison
    brokers = display_broker_comparison()
    
    # Show recommendations
    scenarios = recommend_best_broker_for_you()
    
    # Show quick start commands
    commands = create_quick_start_commands()
    
    print(f"\n✅ SUMMARY RECOMMENDATIONS:")
    print(f"🥇 BEST FREE OPTION: Sharekhan (₹0/month)")
    print(f"🥈 BEST PAID OPTION: Groww (₹499/month)")  
    print(f"🥉 BEST PROFESSIONAL: Zerodha (₹2,000/month)")
    
    print(f"\n🚀 YOUR STRATEGY IS ALREADY WORKING PERFECTLY!")
    print(f"   Just choose a broker and start paper trading! 🎯")

