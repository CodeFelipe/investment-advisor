"""
Tests for fund analyzer.
"""
import pytest
from src.data_models import (
    APVFund, AssetComposition, HistoricalReturns, RiskMetrics
)
from src.fund_analyzer import FundAnalyzer


@pytest.fixture
def sample_fund():
    """Create a sample fund for testing."""
    composition = AssetComposition(stocks=70, bonds=20, cash=10)
    returns = HistoricalReturns(
        one_year=12.5,
        three_year=10.2,
        five_year=9.8
    )
    risk = RiskMetrics(volatility=18.5, sharpe_ratio=1.3)
    
    return APVFund(
        name="Test Fund A",
        fund_type="A",
        administrative_commission=0.95,
        insurance_premium=0.15,
        asset_composition=composition,
        historical_returns=returns,
        risk_metrics=risk,
        strategy_description="Test strategy"
    )


def test_fund_analyzer_initialization():
    """Test fund analyzer initialization."""
    analyzer = FundAnalyzer()
    assert analyzer.weight_returns == 0.4
    assert analyzer.weight_fees == 0.3
    assert analyzer.weight_risk == 0.3


def test_score_fund(sample_fund):
    """Test fund scoring."""
    analyzer = FundAnalyzer()
    score = analyzer.score_fund(sample_fund)
    
    assert 0 <= score <= 100
    assert isinstance(score, float)


def test_score_returns(sample_fund):
    """Test returns scoring."""
    analyzer = FundAnalyzer()
    score = analyzer._score_returns(sample_fund)
    
    assert 0 <= score <= 100
    # With good returns, score should be above 50
    assert score > 50


def test_score_fees(sample_fund):
    """Test fees scoring."""
    analyzer = FundAnalyzer()
    score = analyzer._score_fees(sample_fund)
    
    assert 0 <= score <= 100
    # Total fees = 1.1%, should score well
    assert score > 50


def test_score_risk(sample_fund):
    """Test risk scoring."""
    analyzer = FundAnalyzer()
    score = analyzer._score_risk(sample_fund)
    
    assert 0 <= score <= 100


def test_recommend_fund_type_conservative():
    """Test fund type recommendation for conservative profile."""
    analyzer = FundAnalyzer()
    
    fund_type = analyzer.recommend_fund_type('conservative', 3)
    assert fund_type in ['A', 'B']
    
    fund_type = analyzer.recommend_fund_type('conservative', 7)
    assert fund_type in ['A', 'B']


def test_recommend_fund_type_aggressive():
    """Test fund type recommendation for aggressive profile."""
    analyzer = FundAnalyzer()
    
    fund_type = analyzer.recommend_fund_type('aggressive', 3)
    assert fund_type in ['C', 'D']
    
    fund_type = analyzer.recommend_fund_type('aggressive', 15)
    assert fund_type == 'E'


def test_analyze_allocation_fit(sample_fund):
    """Test allocation fit analysis."""
    analyzer = FundAnalyzer()
    
    target = {'stocks': 70, 'bonds': 20, 'cash': 10}
    fit = analyzer.analyze_allocation_fit(sample_fund, target)
    
    assert 'fit_score' in fit
    assert 'recommendation' in fit
    assert fit['fit_score'] > 90  # Perfect match


def test_compare_funds(sample_fund):
    """Test fund comparison."""
    analyzer = FundAnalyzer()
    
    # Create second fund
    composition2 = AssetComposition(stocks=50, bonds=40, cash=10)
    returns2 = HistoricalReturns(one_year=8.0, three_year=7.5)
    risk2 = RiskMetrics(volatility=12.0, sharpe_ratio=1.1)
    
    fund2 = APVFund(
        name="Test Fund B",
        fund_type="B",
        administrative_commission=1.2,
        insurance_premium=0.2,
        asset_composition=composition2,
        historical_returns=returns2,
        risk_metrics=risk2
    )
    
    comparison = analyzer.compare_funds([sample_fund, fund2])
    
    assert len(comparison) == 2
    assert 'Score' in comparison.columns
    assert 'Fund Name' in comparison.columns


def test_generate_fund_report(sample_fund):
    """Test fund report generation."""
    analyzer = FundAnalyzer()
    report = analyzer.generate_fund_report(sample_fund)
    
    assert isinstance(report, str)
    assert 'Test Fund A' in report
    assert 'Score:' in report
    assert 'ASSET ALLOCATION' in report
