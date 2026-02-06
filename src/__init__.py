"""Investment Advisor System - Source Package."""
from .data_models import (
    AssetComposition,
    HistoricalReturns,
    RiskMetrics,
    APVFund,
    Investment,
    PortfolioRecommendation,
    UserProfile,
    PortfolioAllocation
)
from .pdf_processor import PDFProcessor
from .api_manager import APIManager
from .fund_analyzer import FundAnalyzer
from .portfolio_optimizer import PortfolioOptimizer
from .web_scraper import WebScraper

__all__ = [
    'AssetComposition',
    'HistoricalReturns',
    'RiskMetrics',
    'APVFund',
    'Investment',
    'PortfolioRecommendation',
    'UserProfile',
    'PortfolioAllocation',
    'PDFProcessor',
    'APIManager',
    'FundAnalyzer',
    'PortfolioOptimizer',
    'WebScraper',
]
