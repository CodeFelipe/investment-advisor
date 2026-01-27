"""
Tests for data models.
"""
import pytest
from datetime import datetime
from src.data_models import (
    AssetComposition, HistoricalReturns, RiskMetrics,
    APVFund, Investment, UserProfile,
    PortfolioRecommendation, PortfolioAllocation
)


def test_asset_composition_validation():
    """Test asset composition validation."""
    comp = AssetComposition(stocks=60, bonds=30, cash=10)
    assert comp.validate_total() == True
    
    comp2 = AssetComposition(stocks=70, bonds=20, cash=10, other=0)
    assert comp2.validate_total() == True


def test_asset_composition_invalid():
    """Test invalid asset composition."""
    comp = AssetComposition(stocks=60, bonds=30, cash=20)
    assert comp.validate_total() == False


def test_apv_fund_creation():
    """Test APV fund model creation."""
    composition = AssetComposition(stocks=70, bonds=20, cash=10)
    returns = HistoricalReturns(one_year=10.5, three_year=8.2)
    risk = RiskMetrics(volatility=15.3, sharpe_ratio=1.2)
    
    fund = APVFund(
        name="Test Fund A",
        fund_type="A",
        administrative_commission=0.95,
        insurance_premium=0.15,
        asset_composition=composition,
        historical_returns=returns,
        risk_metrics=risk,
        strategy_description="Balanced growth strategy"
    )
    
    assert fund.name == "Test Fund A"
    assert fund.fund_type == "A"
    assert fund.administrative_commission == 0.95
    assert isinstance(fund.extracted_date, datetime)


def test_investment_model():
    """Test investment model."""
    inv = Investment(
        symbol="AAPL",
        name="Apple Inc.",
        asset_type="stocks",
        current_price=175.50,
        currency="USD",
        market="US"
    )
    
    assert inv.symbol == "AAPL"
    assert inv.asset_type == "stocks"
    assert inv.current_price == 175.50


def test_user_profile():
    """Test user profile model."""
    profile = UserProfile(
        initial_capital=1500000,
        monthly_contribution=200,
        time_horizon=5,
        risk_tolerance="aggressive",
        target_stocks=75,
        target_crypto=17.5,
        target_bonds=7.5,
        markets=["US", "Global"]
    )
    
    assert profile.risk_tolerance == "aggressive"
    assert profile.target_stocks == 75
    assert len(profile.markets) == 2


def test_portfolio_recommendation():
    """Test portfolio recommendation model."""
    asset = Investment(
        symbol="MSFT",
        name="Microsoft Corp",
        asset_type="stocks",
        current_price=380.0,
        currency="USD"
    )
    
    rec = PortfolioRecommendation(
        asset=asset,
        allocation_percentage=15.5,
        reasoning="Strong tech leader with consistent growth",
        score=85.5
    )
    
    assert rec.allocation_percentage == 15.5
    assert rec.score == 85.5
    assert rec.asset.symbol == "MSFT"


def test_portfolio_allocation():
    """Test complete portfolio allocation."""
    profile = UserProfile(
        initial_capital=1500000,
        monthly_contribution=200,
        time_horizon=5,
        risk_tolerance="aggressive",
        target_stocks=75,
        target_crypto=17.5,
        target_bonds=7.5,
        markets=["US"]
    )
    
    asset1 = Investment(
        symbol="AAPL",
        name="Apple Inc.",
        asset_type="stocks",
        current_price=175.50
    )
    
    rec1 = PortfolioRecommendation(
        asset=asset1,
        allocation_percentage=50.0,
        reasoning="Test",
        score=80.0
    )
    
    portfolio = PortfolioAllocation(
        user_profile=profile,
        recommendations=[rec1],
        total_score=80.0
    )
    
    assert len(portfolio.recommendations) == 1
    assert portfolio.total_score == 80.0
    assert isinstance(portfolio.rebalancing_date, datetime)
