#!/usr/bin/env python3
"""
Pre-Live Trading Testing Suite

Comprehensive testing framework to validate strategy performance
before deploying to live Indian markets.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class PreLiveTestingSuite:
    """
    Comprehensive testing suite for validating trading strategies
    before live deployment in Indian markets.
    """
    
    def __init__(self, strategy_results=None):
        """Initialize testing suite with strategy results"""
        self.strategy_results = strategy_results or {}
        self.test_results = {}
        
        print("🧪 Pre-Live Testing Suite Initialized")
        print("   Ready to run comprehensive validation tests")
    
    def run_walk_forward_analysis(self, data, strategy_func, window_months=6, step_months=1):
        """
        Walk-Forward Analysis: Test strategy on rolling windows
        
        This is CRITICAL for Indian markets due to:
        - Changing market regimes
        - Regulatory changes
        - Economic policy shifts
        """
        
        print("\n📈 WALK-FORWARD ANALYSIS")
        print("="*50)
        
        if len(data) < 252:  # Less than 1 year of data
            print("❌ Insufficient data for walk-forward analysis")
            return None
        
        results = []
        window_days = window_months * 21  # Approximate trading days per month
        step_days = step_months * 21
        
        # Create rolling windows
        for start_idx in range(0, len(data) - window_days, step_days):
            end_idx = start_idx + window_days
            
            if end_idx >= len(data):
                break
            
            # Extract window data
            window_data = data.iloc[start_idx:end_idx]
            window_start = window_data.index[0]
            window_end = window_data.index[-1]
            
            # Run strategy on window
            try:
                window_result = strategy_func(window_data)
                
                results.append({
                    'start_date': window_start,
                    'end_date': window_end,
                    'total_return': window_result.get('total_return', 0),
                    'win_rate': window_result.get('win_rate', 0),
                    'max_drawdown': window_result.get('max_drawdown', 0),
                    'sharpe_ratio': window_result.get('sharpe_ratio', 0),
                    'total_trades': window_result.get('total_trades', 0)
                })
                
            except Exception as e:
                print(f"⚠️  Error in window {window_start} to {window_end}: {e}")
                continue
        
        if not results:
            print("❌ No valid walk-forward results")
            return None
        
        # Analyze results
        df_results = pd.DataFrame(results)
        
        print(f"✅ Completed {len(results)} walk-forward windows")
        print(f"   Average Return: {df_results['total_return'].mean():.2%}")
        print(f"   Return Std Dev: {df_results['total_return'].std():.2%}")
        print(f"   Average Win Rate: {df_results['win_rate'].mean():.2%}")
        print(f"   Consistent Periods: {(df_results['total_return'] > 0).sum()}/{len(results)}")
        
        # Store results
        self.test_results['walk_forward'] = df_results
        
        return df_results
    
    def run_monte_carlo_simulation(self, base_returns, num_simulations=1000, periods=252):
        """
        Monte Carlo Simulation: Test strategy under various scenarios
        
        Critical for understanding:
        - Potential worst-case scenarios
        - Distribution of possible outcomes
        - Risk of ruin probability
        """
        
        print(f"\n🎲 MONTE CARLO SIMULATION ({num_simulations:,} scenarios)")
        print("="*50)
        
        if len(base_returns) < 30:
            print("❌ Insufficient return data for Monte Carlo")
            return None
        
        # Calculate return statistics
        mean_return = base_returns.mean()
        std_return = base_returns.std()
        
        print(f"   Base Statistics:")
        print(f"   Mean Daily Return: {mean_return:.4f}")
        print(f"   Daily Volatility: {std_return:.4f}")
        
        # Run simulations
        simulation_results = []
        
        for sim in range(num_simulations):
            # Generate random returns based on historical distribution
            random_returns = np.random.normal(mean_return, std_return, periods)
            
            # Calculate cumulative performance
            cumulative_returns = (1 + pd.Series(random_returns)).cumprod()
            final_return = cumulative_returns.iloc[-1] - 1
            
            # Calculate maximum drawdown
            running_max = cumulative_returns.expanding().max()
            drawdown = (cumulative_returns - running_max) / running_max
            max_drawdown = drawdown.min()
            
            simulation_results.append({
                'final_return': final_return,
                'max_drawdown': max_drawdown,
                'volatility': random_returns.std() * np.sqrt(252)
            })
        
        df_sims = pd.DataFrame(simulation_results)
        
        # Analyze results
        print(f"\n📊 Simulation Results:")
        print(f"   Average Final Return: {df_sims['final_return'].mean():.2%}")
        print(f"   Median Final Return: {df_sims['final_return'].median():.2%}")
        print(f"   5th Percentile (VaR): {df_sims['final_return'].quantile(0.05):.2%}")
        print(f"   95th Percentile: {df_sims['final_return'].quantile(0.95):.2%}")
        print(f"   Probability of Loss: {(df_sims['final_return'] < 0).mean():.2%}")
        print(f"   Average Max Drawdown: {df_sims['max_drawdown'].mean():.2%}")
        print(f"   Worst Drawdown (5th %ile): {df_sims['max_drawdown'].quantile(0.05):.2%}")
        
        # Store results
        self.test_results['monte_carlo'] = df_sims
        
        return df_sims
    
    def run_sensitivity_analysis(self, base_params, strategy_func, data):
        """
        Sensitivity Analysis: Test how parameter changes affect performance
        
        Essential for:
        - Understanding parameter robustness
        - Avoiding overfitting
        - Finding optimal ranges
        """
        
        print("\n🎯 SENSITIVITY ANALYSIS")
        print("="*50)
        
        # Define parameter variations
        param_variations = {
            'threshold': [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10],
            'take_profit': [0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10, 0.12],
            'stop_loss': [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.08, 0.10],
            'confirmations': [1, 2, 3],
            'max_risk': [0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.15]
        }
        
        sensitivity_results = {}
        
        for param_name, values in param_variations.items():
            print(f"\n   Testing {param_name}...")
            param_results = []
            
            for value in values:
                # Create modified parameters
                test_params = base_params.copy()
                test_params[param_name] = value
                
                try:
                    # Run strategy with modified parameters
                    result = strategy_func(data, **test_params)
                    
                    param_results.append({
                        'parameter_value': value,
                        'total_return': result.get('total_return', 0),
                        'win_rate': result.get('win_rate', 0),
                        'max_drawdown': result.get('max_drawdown', 0),
                        'total_trades': result.get('total_trades', 0),
                        'sharpe_ratio': result.get('sharpe_ratio', 0)
                    })
                    
                except Exception as e:
                    print(f"     ⚠️ Error with {param_name}={value}: {e}")
                    continue
            
            if param_results:
                df_param = pd.DataFrame(param_results)
                sensitivity_results[param_name] = df_param
                
                # Find optimal value
                best_idx = df_param['total_return'].idxmax()
                best_value = df_param.iloc[best_idx]['parameter_value']
                best_return = df_param.iloc[best_idx]['total_return']
                
                print(f"     Optimal {param_name}: {best_value} (Return: {best_return:.2%})")
        
        # Store results
        self.test_results['sensitivity'] = sensitivity_results
        
        return sensitivity_results
    
    def run_stress_testing(self, data, strategy_func):
        """
        Stress Testing: Test strategy under extreme market conditions
        
        Simulates:
        - Market crashes (2008, 2020 style)
        - High volatility periods
        - Trending markets
        - Sideways markets
        """
        
        print("\n⚡ STRESS TESTING")
        print("="*50)
        
        stress_scenarios = {
            'market_crash': {
                'description': 'Severe market decline (-30% over 3 months)',
                'returns': np.random.normal(-0.02, 0.05, 63)  # 3 months of bad returns
            },
            'high_volatility': {
                'description': 'High volatility period (double normal vol)',
                'returns': np.random.normal(0.001, 0.04, 126)  # 6 months high vol
            },
            'strong_trend_up': {
                'description': 'Strong uptrend (+50% over 6 months)',
                'returns': np.random.normal(0.015, 0.02, 126)  # 6 months uptrend
            },
            'strong_trend_down': {
                'description': 'Strong downtrend (-40% over 6 months)',
                'returns': np.random.normal(-0.01, 0.025, 126)  # 6 months downtrend
            },
            'sideways_market': {
                'description': 'Sideways choppy market (high vol, no trend)',
                'returns': np.random.normal(0.0, 0.03, 189)  # 9 months sideways
            }
        }
        
        stress_results = {}
        
        for scenario_name, scenario in stress_scenarios.items():
            print(f"\n   Testing: {scenario['description']}")
            
            try:
                # Create synthetic price data from returns
                synthetic_returns = pd.Series(scenario['returns'])
                synthetic_prices = (1 + synthetic_returns).cumprod() * data['Close'].iloc[0]
                
                # Create synthetic OHLC data
                synthetic_data = pd.DataFrame({
                    'Open': synthetic_prices * np.random.uniform(0.99, 1.01, len(synthetic_prices)),
                    'High': synthetic_prices * np.random.uniform(1.00, 1.02, len(synthetic_prices)),
                    'Low': synthetic_prices * np.random.uniform(0.98, 1.00, len(synthetic_prices)),
                    'Close': synthetic_prices,
                    'Volume': np.random.randint(100000, 1000000, len(synthetic_prices))
                }, index=pd.date_range(start='2024-01-01', periods=len(synthetic_prices), freq='D'))
                
                # Run strategy on synthetic data
                result = strategy_func(synthetic_data)
                
                stress_results[scenario_name] = {
                    'description': scenario['description'],
                    'total_return': result.get('total_return', 0),
                    'win_rate': result.get('win_rate', 0),
                    'max_drawdown': result.get('max_drawdown', 0),
                    'total_trades': result.get('total_trades', 0),
                    'sharpe_ratio': result.get('sharpe_ratio', 0)
                }
                
                print(f"     Return: {result.get('total_return', 0):.2%}")
                print(f"     Max DD: {result.get('max_drawdown', 0):.2%}")
                print(f"     Trades: {result.get('total_trades', 0)}")
                
            except Exception as e:
                print(f"     ❌ Error in {scenario_name}: {e}")
                continue
        
        # Store results
        self.test_results['stress_testing'] = stress_results
        
        return stress_results
    
    def run_regime_analysis(self, data, strategy_func, regime_periods=None):
        """
        Regime Analysis: Test strategy performance across different market regimes
        
        Analyzes:
        - Bull markets
        - Bear markets  
        - High/low volatility periods
        - Different economic cycles
        """
        
        print("\n📊 REGIME ANALYSIS")
        print("="*50)
        
        if regime_periods is None:
            # Auto-detect regimes based on rolling returns
            returns = data['Close'].pct_change()
            
            # Define regimes based on 3-month rolling returns
            rolling_returns = returns.rolling(window=63).mean()  # ~3 months
            rolling_vol = returns.rolling(window=63).std()
            
            # Classify regimes
            bull_threshold = rolling_returns.quantile(0.7)
            bear_threshold = rolling_returns.quantile(0.3)
            high_vol_threshold = rolling_vol.quantile(0.7)
            
            regime_periods = {
                'bull_market': data[rolling_returns > bull_threshold],
                'bear_market': data[rolling_returns < bear_threshold],
                'high_volatility': data[rolling_vol > high_vol_threshold],
                'low_volatility': data[rolling_vol < rolling_vol.quantile(0.3)]
            }
        
        regime_results = {}
        
        for regime_name, regime_data in regime_periods.items():
            if len(regime_data) < 50:  # Need minimum data
                print(f"   ⚠️ Insufficient data for {regime_name}")
                continue
            
            print(f"\n   Analyzing {regime_name} ({len(regime_data)} periods)")
            
            try:
                result = strategy_func(regime_data)
                
                regime_results[regime_name] = {
                    'periods': len(regime_data),
                    'total_return': result.get('total_return', 0),
                    'win_rate': result.get('win_rate', 0),
                    'max_drawdown': result.get('max_drawdown', 0),
                    'total_trades': result.get('total_trades', 0),
                    'avg_return_per_trade': result.get('total_return', 0) / max(result.get('total_trades', 1), 1)
                }
                
                print(f"     Return: {result.get('total_return', 0):.2%}")
                print(f"     Win Rate: {result.get('win_rate', 0):.2%}")
                print(f"     Trades: {result.get('total_trades', 0)}")
                
            except Exception as e:
                print(f"     ❌ Error in {regime_name}: {e}")
                continue
        
        # Store results
        self.test_results['regime_analysis'] = regime_results
        
        return regime_results
    
    def calculate_risk_metrics(self, returns_series):
        """Calculate comprehensive risk metrics"""
        
        if len(returns_series) == 0:
            return {}
        
        returns_series = returns_series.dropna()
        
        # Basic metrics
        total_return = (1 + returns_series).prod() - 1
        annualized_return = (1 + total_return) ** (252 / len(returns_series)) - 1
        volatility = returns_series.std() * np.sqrt(252)
        
        # Risk metrics
        downside_returns = returns_series[returns_series < 0]
        downside_vol = downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 else 0
        
        # Sharpe ratio
        risk_free_rate = 0.06  # Assume 6% risk-free rate for India
        sharpe_ratio = (annualized_return - risk_free_rate) / volatility if volatility > 0 else 0
        
        # Sortino ratio
        sortino_ratio = (annualized_return - risk_free_rate) / downside_vol if downside_vol > 0 else 0
        
        # Maximum drawdown
        cumulative = (1 + returns_series).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # VaR (Value at Risk)
        var_95 = returns_series.quantile(0.05)
        var_99 = returns_series.quantile(0.01)
        
        # Expected Shortfall (Conditional VaR)
        es_95 = returns_series[returns_series <= var_95].mean()
        es_99 = returns_series[returns_series <= var_99].mean()
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'max_drawdown': max_drawdown,
            'var_95': var_95,
            'var_99': var_99,
            'expected_shortfall_95': es_95,
            'expected_shortfall_99': es_99,
            'win_rate': (returns_series > 0).mean(),
            'avg_win': returns_series[returns_series > 0].mean(),
            'avg_loss': returns_series[returns_series < 0].mean(),
            'profit_factor': abs(returns_series[returns_series > 0].sum() / returns_series[returns_series < 0].sum()) if returns_series[returns_series < 0].sum() != 0 else np.inf
        }
    
    def generate_comprehensive_report(self):
        """Generate comprehensive testing report"""
        
        print("\n📋 COMPREHENSIVE TESTING REPORT")
        print("="*70)
        
        if not self.test_results:
            print("❌ No test results available")
            return
        
        # Walk-Forward Analysis Summary
        if 'walk_forward' in self.test_results:
            wf_results = self.test_results['walk_forward']
            print(f"\n📈 Walk-Forward Analysis:")
            print(f"   Periods Tested: {len(wf_results)}")
            print(f"   Consistent Performance: {(wf_results['total_return'] > 0).mean():.1%}")
            print(f"   Average Return: {wf_results['total_return'].mean():.2%} ± {wf_results['total_return'].std():.2%}")
            print(f"   Best Period: {wf_results['total_return'].max():.2%}")
            print(f"   Worst Period: {wf_results['total_return'].min():.2%}")
        
        # Monte Carlo Summary
        if 'monte_carlo' in self.test_results:
            mc_results = self.test_results['monte_carlo']
            print(f"\n🎲 Monte Carlo Simulation:")
            print(f"   Scenarios Tested: {len(mc_results):,}")
            print(f"   Probability of Profit: {(mc_results['final_return'] > 0).mean():.1%}")
            print(f"   Expected Return: {mc_results['final_return'].mean():.2%}")
            print(f"   5% VaR: {mc_results['final_return'].quantile(0.05):.2%}")
            print(f"   95% Confidence: {mc_results['final_return'].quantile(0.95):.2%}")
        
        # Sensitivity Analysis Summary
        if 'sensitivity' in self.test_results:
            print(f"\n🎯 Sensitivity Analysis:")
            sens_results = self.test_results['sensitivity']
            for param, results in sens_results.items():
                best_idx = results['total_return'].idxmax()
                best_value = results.iloc[best_idx]['parameter_value']
                best_return = results.iloc[best_idx]['total_return']
                print(f"   Optimal {param}: {best_value} (Return: {best_return:.2%})")
        
        # Stress Testing Summary
        if 'stress_testing' in self.test_results:
            print(f"\n⚡ Stress Testing:")
            stress_results = self.test_results['stress_testing']
            for scenario, result in stress_results.items():
                print(f"   {scenario}: Return {result['total_return']:.2%}, DD {result['max_drawdown']:.2%}")
        
        # Regime Analysis Summary
        if 'regime_analysis' in self.test_results:
            print(f"\n📊 Regime Analysis:")
            regime_results = self.test_results['regime_analysis']
            for regime, result in regime_results.items():
                print(f"   {regime}: Return {result['total_return']:.2%}, Win Rate {result['win_rate']:.1%}")
        
        # Final Recommendations
        print(f"\n✅ FINAL RECOMMENDATIONS:")
        print(f"   1. Strategy shows {'consistent' if self._is_consistent() else 'inconsistent'} performance")
        print(f"   2. Risk level is {'acceptable' if self._is_risk_acceptable() else 'high'}")
        print(f"   3. Ready for live trading: {'YES' if self._is_ready_for_live() else 'NO - needs improvement'}")
        
        return self.test_results
    
    def _is_consistent(self):
        """Check if strategy shows consistent performance"""
        if 'walk_forward' in self.test_results:
            wf_results = self.test_results['walk_forward']
            return (wf_results['total_return'] > 0).mean() >= 0.6
        return False
    
    def _is_risk_acceptable(self):
        """Check if risk levels are acceptable"""
        if 'monte_carlo' in self.test_results:
            mc_results = self.test_results['monte_carlo']
            return mc_results['max_drawdown'].quantile(0.05) > -0.25  # Max 25% drawdown
        return False
    
    def _is_ready_for_live(self):
        """Overall assessment if ready for live trading"""
        return self._is_consistent() and self._is_risk_acceptable()

if __name__ == "__main__":
    print("🧪 Pre-Live Testing Suite")
    print("Ready for comprehensive strategy validation!")

