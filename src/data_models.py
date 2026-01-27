"""
Data models for investment advisor system.
"""
from typing import Optional, List, Dict
from datetime import datetime
from pydantic import BaseModel, Field


class AssetComposition(BaseModel):
    """Asset allocation composition."""
    stocks: float = Field(ge=0, le=100, description="Percentage in stocks")
    bonds: float = Field(ge=0, le=100, description="Percentage in bonds")
    cash: float = Field(ge=0, le=100, description="Percentage in cash")
    other: float = Field(default=0, ge=0, le=100, description="Percentage in other assets")
    
    def validate_total(self) -> bool:
        """Validate that percentages sum to approximately 100."""
        total = self.stocks + self.bonds + self.cash + self.other
        return abs(total - 100) < 0.1


class HistoricalReturns(BaseModel):
    """Historical return data."""
    one_year: Optional[float] = None
    three_year: Optional[float] = None
    five_year: Optional[float] = None
    ten_year: Optional[float] = None


class RiskMetrics(BaseModel):
    """Risk and volatility metrics."""
    volatility: Optional[float] = None
    sharpe_ratio: Optional[float] = None
    max_drawdown: Optional[float] = None
    beta: Optional[float] = None


class APVFund(BaseModel):
    """APV fund data model."""
    name: str
    fund_type: str = Field(description="Fund type: A, B, C, D, or E")
    administrative_commission: float = Field(description="Administrative commission in percentage")
    insurance_premium: float = Field(description="Insurance premium in percentage")
    asset_composition: AssetComposition
    historical_returns: HistoricalReturns
    risk_metrics: RiskMetrics
    strategy_description: str = Field(default="")
    extracted_date: datetime = Field(default_factory=datetime.now)


class Investment(BaseModel):
    """Generic investment model."""
    symbol: str
    name: str
    asset_type: str = Field(description="stocks, bonds, crypto, etf")
    current_price: float
    currency: str = Field(default="USD")
    market: str = Field(default="US")


class PortfolioRecommendation(BaseModel):
    """Portfolio recommendation model."""
    asset: Investment
    allocation_percentage: float = Field(ge=0, le=100)
    reasoning: str
    score: float = Field(ge=0, le=100, description="Investment score 0-100")


class UserProfile(BaseModel):
    """User investment profile."""
    initial_capital: float = Field(description="Initial capital in CLP")
    monthly_contribution: float = Field(description="Monthly contribution in USD")
    time_horizon: int = Field(description="Investment time horizon in years")
    risk_tolerance: str = Field(description="conservative, moderate, aggressive")
    target_stocks: float = Field(ge=0, le=100, description="Target % in stocks")
    target_crypto: float = Field(ge=0, le=100, description="Target % in crypto")
    target_bonds: float = Field(ge=0, le=100, description="Target % in bonds")
    markets: List[str] = Field(default=["US", "Global"])


class PortfolioAllocation(BaseModel):
    """Complete portfolio allocation."""
    user_profile: UserProfile
    recommendations: List[PortfolioRecommendation]
    total_score: float
    expected_return: Optional[float] = None
    expected_risk: Optional[float] = None
    rebalancing_date: datetime = Field(default_factory=datetime.now)
