#!/usr/bin/env python3
"""
Adjusted ₹20,000 Strategy - Realistic Indian Options Trading

Adjusted strategy accounting for ₹20,000 capital limitations 
and realistic Indian option lot sizes with practical solutions.
"""

import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def analyze_20k_reality_check():
    """Reality check for ₹20,000 in Indian F&O market"""
    
    print("⚠️ REALITY CHECK: ₹20,000 IN INDIAN F&O MARKET")
    print("="*60)
    
    # Actual Indian option lot sizes and costs
    option_costs = {
        'NIFTY 50': {
            'lot_size': 25,
            'typical_premium': 200,  # ₹200 per contract
            'total_cost': 25 * 200,  # ₹5,000
            'margin_required': 75000,  # For selling
            'feasible_with_20k': 'BUYING ONLY'
        },
        
        'BANKNIFTY': {
            'lot_size': 15,
            'typical_premium': 400,
            'total_cost': 15 * 400,  # ₹6,000
            'margin_required': 85000,
            'feasible_with_20k': 'BUYING ONLY'
        },
        
        'RELIANCE': {
            'lot_size': 250,
            'typical_premium': 40,
            'total_cost': 250 * 40,  # ₹10,000
            'margin_required': 45000,
            'feasible_with_20k': 'TIGHT BUT POSSIBLE'
        },
        
        'HDFCBANK': {
            'lot_size': 550,
            'typical_premium': 25,
            'total_cost': 550 * 25,  # ₹13,750
            'margin_required': 55000,
            'feasible_with_20k': 'RISKY - TOO MUCH'
        },
        
        'INFY': {
            'lot_size': 300,
            'typical_premium': 45,
            'total_cost': 300 * 45,  # ₹13,500
            'margin_required': 35000,
            'feasible_with_20k': 'RISKY - TOO MUCH'
        }
    }
    
    print(f"📊 OPTION COST ANALYSIS WITH ₹20,000:")
    print("-" * 80)
    print(f"{'Asset':<12} {'Lot Size':<9} {'Premium':<8} {'Total Cost':<11} {'% of 20K':<9} {'Feasible':<15}")
    print("-" * 80)
    
    feasible_options = {}
    
    for asset, data in option_costs.items():
        cost_percentage = (data['total_cost'] / 20000) * 100
        feasible = cost_percentage <= 50  # Only if less than 50% of capital
        
        if feasible:
            feasible_options[asset] = data
        
        print(f"{asset:<12} {data['lot_size']:<9} ₹{data['typical_premium']:<7} ₹{data['total_cost']:<9,} {cost_percentage:<8.1f}% {data['feasible_with_20k']:<15}")
    
    print(f"\n🎯 KEY INSIGHTS:")
    print(f"   • ₹20,000 is CHALLENGING for Indian F&O")
    print(f"   • Can afford 1-2 positions maximum")
    print(f"   • Must focus on BUYING options only")
    print(f"   • SELLING options requires 3-4x more capital")
    print(f"   • Need ₹50,000+ for comfortable F&O trading")
    
    return feasible_options

def create_realistic_20k_strategy():
    """Create realistic strategy for ₹20,000"""
    
    print(f"\n💡 REALISTIC ₹20,000 STRATEGY")
    print("="*50)
    
    # Adjusted approach for small capital
    strategies = {
        'CONSERVATIVE': {
            'approach': 'Single Asset Focus',
            'asset': 'NIFTY 50',
            'cost_per_trade': 5000,
            'positions': 1,
            'risk_per_trade': 0.25,  # 25% of capital per trade
            'expected_monthly_trades': 8,
            'expected_win_rate': 0.60,
            'expected_profit_per_win': 2000,
            'expected_loss_per_loss': -4000  # Options can expire worthless
        },
        
        'MODERATE': {
            'approach': 'Alternating Assets',
            'asset': 'NIFTY 50 + RELIANCE',
            'cost_per_trade': 7500,
            'positions': 1,
            'risk_per_trade': 0.375,
            'expected_monthly_trades': 10,
            'expected_win_rate': 0.58,
            'expected_profit_per_win': 3000,
            'expected_loss_per_loss': -6000
        },
        
        'AGGRESSIVE': {
            'approach': 'Quick Scalping',
            'asset': 'NIFTY 50 (Intraday)',
            'cost_per_trade': 5000,
            'positions': 2,
            'risk_per_trade': 0.50,
            'expected_monthly_trades': 20,
            'expected_win_rate': 0.55,
            'expected_profit_per_win': 1500,
            'expected_loss_per_loss': -4000
        }
    }
    
    print(f"📋 STRATEGY OPTIONS FOR ₹20,000:")
    
    for strategy_name, params in strategies.items():
        print(f"\n🎯 {strategy_name} STRATEGY:")
        print(f"   Approach: {params['approach']}")
        print(f"   Asset Focus: {params['asset']}")
        print(f"   Cost per Trade: ₹{params['cost_per_trade']:,}")
        print(f"   Max Positions: {params['positions']}")
        print(f"   Risk per Trade: {params['risk_per_trade']:.1%}")
        
        # Calculate monthly performance
        monthly_trades = params['expected_monthly_trades']
        win_rate = params['expected_win_rate']
        profit_per_win = params['expected_profit_per_win']
        loss_per_loss = params['expected_loss_per_loss']
        
        winning_trades = monthly_trades * win_rate
        losing_trades = monthly_trades * (1 - win_rate)
        
        monthly_profit = (winning_trades * profit_per_win) + (losing_trades * loss_per_loss)
        monthly_roi = (monthly_profit / 20000) * 100
        
        print(f"   Monthly Trades: {monthly_trades}")
        print(f"   Expected Monthly P&L: ₹{monthly_profit:,.0f}")
        print(f"   Expected Monthly ROI: {monthly_roi:.1f}%")
        
        # Calculate 6-month projection
        six_month_capital = 20000
        for month in range(6):
            six_month_capital += monthly_profit
            if six_month_capital <= 0:
                break
        
        if six_month_capital > 20000:
            growth_6m = six_month_capital / 20000
            print(f"   6-Month Target: ₹{six_month_capital:,.0f} ({growth_6m:.1f}x)")
        else:
            print(f"   6-Month Target: HIGH RISK OF LOSS")
    
    return strategies

def simulate_conservative_20k_approach():
    """Simulate the most realistic conservative approach"""
    
    print(f"\n📈 CONSERVATIVE ₹20,000 SIMULATION")
    print("="*50)
    print("Focus: NIFTY 50 options buying only")
    
    # Parameters for conservative approach
    starting_capital = 20000
    cost_per_trade = 5000  # 1 NIFTY lot
    trades_per_month = 8
    win_rate = 0.60
    avg_profit_per_win = 2000  # 40% gain on ₹5,000
    avg_loss_per_loss = -4750  # 95% loss (options expire worthless)
    
    print(f"📊 SIMULATION PARAMETERS:")
    print(f"   Starting Capital: ₹{starting_capital:,}")
    print(f"   Cost per Trade: ₹{cost_per_trade:,}")
    print(f"   Trades per Month: {trades_per_month}")
    print(f"   Expected Win Rate: {win_rate:.1%}")
    print(f"   Profit per Win: ₹{avg_profit_per_win:,}")
    print(f"   Loss per Loss: ₹{avg_loss_per_loss:,}")
    
    # Simulate 12 months
    capital_history = [starting_capital]
    current_capital = starting_capital
    
    print(f"\n📅 MONTH-BY-MONTH SIMULATION:")
    print("-" * 70)
    print(f"{'Month':<6} {'Capital':<10} {'Trades':<7} {'Wins':<5} {'Losses':<7} {'P&L':<10} {'ROI':<8}")
    print("-" * 70)
    
    total_trades = 0
    total_wins = 0
    total_losses = 0
    
    for month in range(1, 13):
        if current_capital < cost_per_trade:
            print(f"{month:<6} ₹{current_capital:<8,.0f} {'STOPPED - Insufficient capital'}")
            break
        
        # Simulate monthly trading
        monthly_trades = min(trades_per_month, int(current_capital / cost_per_trade))
        wins = np.random.binomial(monthly_trades, win_rate)
        losses = monthly_trades - wins
        
        monthly_pnl = (wins * avg_profit_per_win) + (losses * avg_loss_per_loss)
        monthly_roi = (monthly_pnl / current_capital) * 100
        
        current_capital += monthly_pnl
        capital_history.append(current_capital)
        
        total_trades += monthly_trades
        total_wins += wins
        total_losses += losses
        
        print(f"{month:<6} ₹{current_capital:<8,.0f} {monthly_trades:<7} {wins:<5} {losses:<7} ₹{monthly_pnl:<8,.0f} {monthly_roi:<7.1f}%")
        
        # Check for major milestones
        if current_capital >= 40000 and month <= 6:
            print(f"   🎉 DOUBLED capital in {month} months!")
        elif current_capital >= 100000 and month <= 12:
            print(f"   🏆 ₹1 Lakh achieved in {month} months!")
        elif current_capital <= 10000:
            print(f"   ⚠️ WARNING: Capital below ₹10,000 in month {month}")
    
    final_capital = current_capital
    total_roi = ((final_capital / starting_capital) - 1) * 100
    overall_win_rate = total_wins / total_trades if total_trades > 0 else 0
    
    print("-" * 70)
    print(f"FINAL: ₹{final_capital:<8,.0f} {total_trades:<7} {total_wins:<5} {total_losses:<7} ₹{final_capital-starting_capital:<8,.0f} {total_roi:<7.1f}%")
    
    return {
        'final_capital': final_capital,
        'total_roi': total_roi,
        'total_trades': total_trades,
        'actual_win_rate': overall_win_rate,
        'capital_history': capital_history
    }

def recommend_alternative_approaches():
    """Recommend alternative approaches for ₹20,000"""
    
    print(f"\n💡 ALTERNATIVE APPROACHES FOR ₹20,000")
    print("="*50)
    
    alternatives = {
        'PAPER TRADING': {
            'description': 'Practice with virtual money first',
            'capital_required': 0,
            'time_needed': '2-3 months',
            'pros': ['No risk', 'Learn the system', 'Build confidence'],
            'cons': ['No real profits', 'Less emotional pressure'],
            'recommendation': 'START HERE - Build expertise'
        },
        
        'WAIT & ACCUMULATE': {
            'description': 'Save up to ₹50,000 for comfortable trading',
            'capital_required': 50000,
            'time_needed': '3-6 months saving',
            'pros': ['Better position sizing', 'Multiple assets', 'Lower stress'],
            'cons': ['Delayed start', 'Opportunity cost'],
            'recommendation': 'BEST APPROACH - More capital = better success'
        },
        
        'EQUITY TRADING': {
            'description': 'Start with stock delivery trading',
            'capital_required': 20000,
            'time_needed': 'Immediate',
            'pros': ['No expiry pressure', 'Lower risk', 'Build experience'],
            'cons': ['Lower returns', 'No leverage'],
            'recommendation': 'SAFE ALTERNATIVE - Build capital first'
        },
        
        'SMALL OPTIONS': {
            'description': 'Very small positions in NIFTY only',
            'capital_required': 20000,
            'time_needed': 'Immediate',
            'pros': ['Start immediately', 'Learn F&O', 'Potential profits'],
            'cons': ['High risk', 'Limited positions', 'Easy to lose capital'],
            'recommendation': 'RISKY - Only if experienced'
        }
    }
    
    for approach_name, details in alternatives.items():
        print(f"\n🎯 {approach_name}:")
        print(f"   Description: {details['description']}")
        print(f"   Capital Required: ₹{details['capital_required']:,}")
        print(f"   Time Needed: {details['time_needed']}")
        print(f"   Recommendation: {details['recommendation']}")
        
        print(f"   Pros:")
        for pro in details['pros']:
            print(f"     ✅ {pro}")
        
        print(f"   Cons:")
        for con in details['cons']:
            print(f"     ⚠️ {con}")

def main():
    """Main analysis for ₹20,000 strategy"""
    
    print("💰 REALISTIC ₹20,000 INDIAN OPTIONS STRATEGY ANALYSIS")
    print("="*70)
    print("Honest assessment of ₹20,000 in Indian F&O market")
    
    # Reality check
    feasible_options = analyze_20k_reality_check()
    
    # Create realistic strategies
    strategies = create_realistic_20k_strategy()
    
    # Simulate conservative approach
    simulation_results = simulate_conservative_20k_approach()
    
    # Recommend alternatives
    recommend_alternative_approaches()
    
    # Final honest assessment
    print(f"\n🎯 HONEST ASSESSMENT FOR ₹20,000")
    print("="*50)
    
    print(f"💰 FINANCIAL REALITY:")
    print(f"   ₹20,000 is SMALL for Indian F&O market")
    print(f"   Can afford only 1-2 positions maximum")
    print(f"   High risk of losing 50-95% on losing trades")
    print(f"   Need ₹50,000+ for comfortable F&O trading")
    
    print(f"📊 SIMULATION RESULTS:")
    print(f"   Final Capital: ₹{simulation_results['final_capital']:,.0f}")
    print(f"   Total ROI: {simulation_results['total_roi']:.1f}%")
    print(f"   Actual Win Rate: {simulation_results['actual_win_rate']:.1%}")
    print(f"   Total Trades: {simulation_results['total_trades']}")
    
    print(f"\n🎪 RECOMMENDATIONS:")
    if simulation_results['final_capital'] > 30000:
        print(f"   🟢 PROCEED: Simulation shows potential")
        print(f"   💡 Start with NIFTY 50 options only")
        print(f"   🛡️ Risk only ₹5,000 per trade")
    else:
        print(f"   🟡 CAUTION: High risk with ₹20,000")
        print(f"   💡 Consider paper trading first")
        print(f"   📈 Or save up to ₹50,000")
    
    print(f"\n🚀 NEXT STEPS:")
    print(f"   1. Paper trade for 2-3 months")
    print(f"   2. Save additional capital to ₹50,000")
    print(f"   3. Start with single NIFTY positions")
    print(f"   4. Scale only after consistent profits")
    print(f"   5. Never risk more than 25% per trade")
    
    return {
        'capital': 20000,
        'feasible': simulation_results['final_capital'] > 20000,
        'final_capital': simulation_results['final_capital'],
        'roi': simulation_results['total_roi'],
        'recommendation': 'PROCEED_WITH_CAUTION' if simulation_results['final_capital'] > 25000 else 'ACCUMULATE_MORE_CAPITAL'
    }

if __name__ == "__main__":
    result = main()
    print(f"\n✅ ₹20,000 analysis complete!")
    print(f"Recommendation: {result['recommendation']} 🎯")

