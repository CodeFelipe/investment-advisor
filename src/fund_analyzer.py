"""
APV Fund Analyzer for comparing and scoring funds.
"""
from typing import List, Dict, Optional
import pandas as pd
from .data_models import APVFund, RiskMetrics


class FundAnalyzer:
    """Analyze and compare APV funds."""
    
    def __init__(self):
        self.weight_returns = 0.4
        self.weight_fees = 0.3
        self.weight_risk = 0.3
    
    def score_fund(self, fund: APVFund, benchmark_returns: Optional[Dict[str, float]] = None) -> float:
        """
        Calculate a comprehensive score for a fund (0-100).
        
        Args:
            fund: APVFund to score
            benchmark_returns: Optional benchmark returns for comparison
            
        Returns:
            Score from 0-100
        """
        scores = {
            'returns': self._score_returns(fund, benchmark_returns),
            'fees': self._score_fees(fund),
            'risk': self._score_risk(fund)
        }
        
        total_score = (
            scores['returns'] * self.weight_returns +
            scores['fees'] * self.weight_fees +
            scores['risk'] * self.weight_risk
        )
        
        return total_score
    
    def _score_returns(self, fund: APVFund, benchmark: Optional[Dict] = None) -> float:
        """Score based on historical returns (0-100)."""
        returns = fund.historical_returns
        
        # Prioritize longer-term returns
        weights = {
            'ten_year': 0.4,
            'five_year': 0.3,
            'three_year': 0.2,
            'one_year': 0.1
        }
        
        total_score = 0
        total_weight = 0
        
        for period, weight in weights.items():
            return_value = getattr(returns, period, None)
            if return_value is not None:
                # Normalize: 0% = 0, 10% = 50, 20%+ = 100
                normalized = min(return_value * 5, 100)
                normalized = max(normalized, 0)
                total_score += normalized * weight
                total_weight += weight
        
        if total_weight == 0:
            return 50  # Default score if no returns available
        
        return total_score / total_weight
    
    def _score_fees(self, fund: APVFund) -> float:
        """Score based on fees - lower is better (0-100)."""
        total_fees = fund.administrative_commission + fund.insurance_premium
        
        # Typical range: 0.5% - 2.5%
        # 0.5% or less = 100, 2.5% or more = 0
        if total_fees <= 0.5:
            return 100
        elif total_fees >= 2.5:
            return 0
        else:
            # Linear scale
            return 100 - ((total_fees - 0.5) / 2.0) * 100
    
    def _score_risk(self, fund: APVFund) -> float:
        """Score based on risk-adjusted returns (0-100)."""
        risk = fund.risk_metrics
        
        # If we have Sharpe ratio, use it
        if risk.sharpe_ratio is not None:
            # Sharpe ratio: <0 = 0, 0-1 = 25-50, 1-2 = 50-75, >2 = 75-100
            if risk.sharpe_ratio <= 0:
                return 0
            elif risk.sharpe_ratio <= 1:
                return 25 + (risk.sharpe_ratio * 25)
            elif risk.sharpe_ratio <= 2:
                return 50 + ((risk.sharpe_ratio - 1) * 25)
            else:
                return min(75 + ((risk.sharpe_ratio - 2) * 12.5), 100)
        
        # If we have volatility, use it
        if risk.volatility is not None:
            # Lower volatility = higher score
            # 5% or less = 100, 25% or more = 0
            if risk.volatility <= 5:
                return 100
            elif risk.volatility >= 25:
                return 0
            else:
                return 100 - ((risk.volatility - 5) / 20) * 100
        
        # Default score if no risk metrics
        return 50
    
    def compare_funds(self, funds: List[APVFund]) -> pd.DataFrame:
        """
        Compare multiple funds and return a comparison table.
        
        Args:
            funds: List of APVFund objects
            
        Returns:
            DataFrame with fund comparison
        """
        if not funds:
            return pd.DataFrame()
        
        comparison_data = []
        
        for fund in funds:
            data = {
                'Fund Name': fund.name,
                'Type': fund.fund_type,
                'Admin Commission (%)': fund.administrative_commission,
                'Insurance Premium (%)': fund.insurance_premium,
                'Total Fees (%)': fund.administrative_commission + fund.insurance_premium,
                'Stocks (%)': fund.asset_composition.stocks,
                'Bonds (%)': fund.asset_composition.bonds,
                'Cash (%)': fund.asset_composition.cash,
                '1Y Return (%)': fund.historical_returns.one_year or 'N/A',
                '3Y Return (%)': fund.historical_returns.three_year or 'N/A',
                '5Y Return (%)': fund.historical_returns.five_year or 'N/A',
                'Volatility (%)': fund.risk_metrics.volatility or 'N/A',
                'Sharpe Ratio': fund.risk_metrics.sharpe_ratio or 'N/A',
                'Score': round(self.score_fund(fund), 2)
            }
            comparison_data.append(data)
        
        df = pd.DataFrame(comparison_data)
        
        # Sort by score (descending)
        df = df.sort_values('Score', ascending=False)
        
        return df
    
    def recommend_fund_type(self, risk_tolerance: str, time_horizon: int) -> str:
        """
        Recommend APV fund type based on risk profile.
        
        Args:
            risk_tolerance: 'conservative', 'moderate', or 'aggressive'
            time_horizon: Investment time horizon in years
            
        Returns:
            Recommended fund type (A, B, C, D, or E)
        """
        # Chilean APV funds:
        # A: Most conservative (mostly bonds)
        # B: Conservative (bonds > stocks)
        # C: Balanced (50-50)
        # D: Aggressive (stocks > bonds)
        # E: Most aggressive (mostly stocks)
        
        if risk_tolerance == 'conservative':
            if time_horizon < 5:
                return 'A'
            else:
                return 'B'
        elif risk_tolerance == 'moderate':
            if time_horizon < 3:
                return 'B'
            elif time_horizon < 10:
                return 'C'
            else:
                return 'D'
        else:  # aggressive
            if time_horizon < 3:
                return 'C'
            elif time_horizon < 10:
                return 'D'
            else:
                return 'E'
    
    def analyze_allocation_fit(self, fund: APVFund, target_allocation: Dict[str, float]) -> Dict:
        """
        Analyze how well a fund's allocation matches target allocation.
        
        Args:
            fund: APVFund to analyze
            target_allocation: Dictionary with target percentages
            
        Returns:
            Dictionary with fit analysis
        """
        composition = fund.asset_composition
        
        # Calculate differences
        stock_diff = abs(composition.stocks - target_allocation.get('stocks', 0))
        bond_diff = abs(composition.bonds - target_allocation.get('bonds', 0))
        cash_diff = abs(composition.cash - target_allocation.get('cash', 0))
        
        total_diff = stock_diff + bond_diff + cash_diff
        
        # Calculate fit score (0-100, where 100 is perfect match)
        fit_score = max(0, 100 - (total_diff / 3))
        
        return {
            'fit_score': round(fit_score, 2),
            'stock_difference': round(stock_diff, 2),
            'bond_difference': round(bond_diff, 2),
            'cash_difference': round(cash_diff, 2),
            'recommendation': 'Good fit' if fit_score >= 70 else 'Poor fit'
        }
    
    def generate_fund_report(self, fund: APVFund) -> str:
        """Generate a text report for a fund."""
        score = self.score_fund(fund)
        
        report = f"""
APV FUND ANALYSIS REPORT
========================

Fund: {fund.name}
Type: {fund.fund_type}
Score: {score:.2f}/100

FEES:
- Administrative Commission: {fund.administrative_commission}%
- Insurance Premium: {fund.insurance_premium}%
- Total Fees: {fund.administrative_commission + fund.insurance_premium}%

ASSET ALLOCATION:
- Stocks: {fund.asset_composition.stocks}%
- Bonds: {fund.asset_composition.bonds}%
- Cash: {fund.asset_composition.cash}%
- Other: {fund.asset_composition.other}%

HISTORICAL RETURNS:
- 1 Year: {fund.historical_returns.one_year or 'N/A'}%
- 3 Years: {fund.historical_returns.three_year or 'N/A'}%
- 5 Years: {fund.historical_returns.five_year or 'N/A'}%
- 10 Years: {fund.historical_returns.ten_year or 'N/A'}%

RISK METRICS:
- Volatility: {fund.risk_metrics.volatility or 'N/A'}%
- Sharpe Ratio: {fund.risk_metrics.sharpe_ratio or 'N/A'}

STRATEGY:
{fund.strategy_description}
"""
        return report
