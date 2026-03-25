"""
Investment Advisor System - Main Entry Point

Complete investment advisor with PDF extraction, financial data integration,
and personalized portfolio recommendations.
"""
import os
import sys
import argparse
from pathlib import Path
from datetime import datetime
import yaml
import json

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.data_models import UserProfile
from src.pdf_processor import PDFProcessor
from src.api_manager import APIManager
from src.fund_analyzer import FundAnalyzer
from src.portfolio_optimizer import PortfolioOptimizer
from src.stock_variation import (
    DEFAULT_TICKERS,
    get_stock_variations,
    format_variation_table,
)


class InvestmentAdvisor:
    """Main investment advisor system."""
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        """Initialize the investment advisor system."""
        self.config = self._load_config(config_path)
        self.output_dir = Path(self.config.get('output_dir', 'output'))
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize components
        self.pdf_processor = PDFProcessor()
        self.api_manager = APIManager()
        self.fund_analyzer = FundAnalyzer()
        
        # Get optimization settings from config
        optimization_config = self.config.get('optimization', {})
        min_position_size = optimization_config.get('min_position_size', 2.0)
        self.portfolio_optimizer = PortfolioOptimizer(self.api_manager, min_position_size)
        
        print("Investment Advisor System initialized")
    
    def _load_config(self, config_path: str) -> dict:
        """Load configuration from YAML file."""
        if not os.path.exists(config_path):
            print(f"Warning: Config file {config_path} not found, using defaults")
            return {}
        
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    
    def _load_user_profile(self) -> UserProfile:
        """Load user profile from config."""
        profile_config = self.config.get('user_profile', {})
        
        return UserProfile(
            initial_capital=profile_config.get('initial_capital_clp', 1500000),
            monthly_contribution=profile_config.get('monthly_contribution_usd', 200),
            time_horizon=profile_config.get('time_horizon_years', 5),
            risk_tolerance=profile_config.get('risk_tolerance', 'aggressive'),
            target_stocks=profile_config.get('target_allocation', {}).get('stocks', 75),
            target_crypto=profile_config.get('target_allocation', {}).get('crypto', 17.5),
            target_bonds=profile_config.get('target_allocation', {}).get('bonds', 7.5),
            markets=profile_config.get('markets', ['US', 'Global'])
        )
    
    def process_pdf(self, pdf_path: str) -> None:
        """
        Process APV fund PDF and generate analysis report.
        
        Args:
            pdf_path: Path to PDF file
        """
        print(f"\n{'='*60}")
        print(f"Processing PDF: {pdf_path}")
        print(f"{'='*60}\n")
        
        # Extract fund data
        fund = self.pdf_processor.extract_fund_data(pdf_path)
        
        if not fund:
            print("Error: Could not extract fund data from PDF")
            return
        
        print(f"Extracted fund: {fund.name}")
        print(f"Fund type: {fund.fund_type}")
        
        # Generate report
        report = self.fund_analyzer.generate_fund_report(fund)
        print(report)
        
        # Export to JSON
        output_file = self.output_dir / f"fund_{fund.fund_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.pdf_processor.export_to_json(fund, str(output_file))
        print(f"\nFund data exported to: {output_file}")
        
        # Analyze fit with user profile
        user_profile = self._load_user_profile()
        target_allocation = {
            'stocks': user_profile.target_stocks,
            'bonds': user_profile.target_bonds,
            'cash': 100 - user_profile.target_stocks - user_profile.target_bonds - user_profile.target_crypto
        }
        
        fit_analysis = self.fund_analyzer.analyze_allocation_fit(fund, target_allocation)
        print(f"\nFit Analysis with User Profile:")
        print(f"Fit Score: {fit_analysis['fit_score']}/100")
        print(f"Recommendation: {fit_analysis['recommendation']}")
    
    def compare_funds(self, pdf_paths: list) -> None:
        """
        Compare multiple APV funds.
        
        Args:
            pdf_paths: List of PDF file paths
        """
        print(f"\n{'='*60}")
        print("Comparing APV Funds")
        print(f"{'='*60}\n")
        
        funds = []
        for pdf_path in pdf_paths:
            print(f"Processing: {pdf_path}")
            fund = self.pdf_processor.extract_fund_data(pdf_path)
            if fund:
                funds.append(fund)
        
        if not funds:
            print("Error: No funds could be extracted")
            return
        
        # Generate comparison
        comparison_df = self.fund_analyzer.compare_funds(funds)
        print("\nFund Comparison:")
        print(comparison_df.to_string(index=False))
        
        # Export comparison
        output_file = self.output_dir / f"fund_comparison_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        comparison_df.to_csv(output_file, index=False)
        print(f"\nComparison exported to: {output_file}")
    
    def generate_portfolio_recommendations(self, custom_assets: list = None) -> None:
        """
        Generate personalized portfolio recommendations.
        
        Args:
            custom_assets: Optional list of specific asset symbols to analyze
        """
        print(f"\n{'='*60}")
        print("Generating Portfolio Recommendations")
        print(f"{'='*60}\n")
        
        # Load user profile
        user_profile = self._load_user_profile()
        
        print("User Profile:")
        print(f"  Initial Capital: ${user_profile.initial_capital:,.0f} CLP")
        print(f"  Monthly Contribution: ${user_profile.monthly_contribution} USD")
        print(f"  Time Horizon: {user_profile.time_horizon} years")
        print(f"  Risk Tolerance: {user_profile.risk_tolerance}")
        print(f"  Target Allocation: {user_profile.target_stocks}% stocks, "
              f"{user_profile.target_crypto}% crypto, {user_profile.target_bonds}% bonds")
        
        # Generate recommendations
        print("\nAnalyzing assets and generating recommendations...")
        portfolio = self.portfolio_optimizer.generate_recommendations(
            user_profile,
            custom_assets
        )
        
        print(f"\nPortfolio Score: {portfolio.total_score:.2f}/100")
        print(f"\nRecommended Allocations:")
        print(f"{'='*60}")
        
        for rec in portfolio.recommendations:
            print(f"\n{rec.asset.symbol} - {rec.asset.name}")
            print(f"  Type: {rec.asset.asset_type}")
            print(f"  Allocation: {rec.allocation_percentage:.2f}%")
            print(f"  Current Price: ${rec.asset.current_price:.2f} {rec.asset.currency}")
            print(f"  Score: {rec.score:.2f}/100")
            print(f"  Reasoning: {rec.reasoning}")
        
        # Export recommendations
        output_file = self.output_dir / f"portfolio_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        self.portfolio_optimizer.export_recommendations(portfolio, str(output_file))
        print(f"\n{'='*60}")
        print(f"Recommendations exported to: {output_file}")
    
    def get_market_overview(self) -> None:
        """Display current market overview."""
        print(f"\n{'='*60}")
        print("Market Overview")
        print(f"{'='*60}\n")
        
        market_data = self.api_manager.get_market_data()
        
        for index_name, data in market_data.items():
            print(f"{index_name}:")
            print(f"  Price: ${data['price']:.2f}")
            change_str = f"+{data['change']:.2f}%" if data['change'] >= 0 else f"{data['change']:.2f}%"
            print(f"  Change: {change_str}")
            print()
    
    def get_stock_variation_summary(
        self, tickers: list = None, sort_by: str = "1M"
    ) -> None:
        """
        Fetch and display percentage-variation table for a list of stock tickers
        across standard time horizons: 1D, 5D, 1M, 3M, 6M, YTD, 1Y.

        Args:
            tickers: List of ticker symbols. Defaults to the built-in watchlist
                     (ABBV, APH, CRSP, KMB, KMI, PLD, VALE).
            sort_by: Column to sort the table by in descending order (default "1M").
        """
        if not tickers:
            tickers = DEFAULT_TICKERS

        print(f"\n{'='*60}")
        print("Stock Variation Summary")
        print(f"Tickers: {', '.join(tickers)}")
        print(f"{'='*60}\n")

        df = get_stock_variations(tickers)
        table = format_variation_table(df, sort_by=sort_by)
        print(table)
        print()

    def run_full_analysis(self, pdf_paths: list = None) -> None:
        """
        Run complete analysis including PDF processing and recommendations.
        
        Args:
            pdf_paths: Optional list of PDF paths to process
        """
        print("\n" + "="*60)
        print("INVESTMENT ADVISOR - FULL ANALYSIS")
        print("="*60)
        
        # Market overview
        self.get_market_overview()
        
        # Process PDFs if provided
        if pdf_paths:
            for pdf_path in pdf_paths:
                if os.path.exists(pdf_path):
                    self.process_pdf(pdf_path)
        
        # Generate portfolio recommendations
        self.generate_portfolio_recommendations()
        
        print("\n" + "="*60)
        print("Analysis Complete!")
        print(f"All outputs saved to: {self.output_dir}")
        print("="*60)


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description='Investment Advisor System - Automated PDF extraction and portfolio analysis'
    )
    
    parser.add_argument(
        '--config',
        default='config/config.yaml',
        help='Path to configuration file (default: config/config.yaml)'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')
    
    # PDF processing command
    pdf_parser = subparsers.add_parser('process-pdf', help='Process APV fund PDF')
    pdf_parser.add_argument('pdf_path', help='Path to PDF file')
    
    # Compare funds command
    compare_parser = subparsers.add_parser('compare-funds', help='Compare multiple funds')
    compare_parser.add_argument('pdf_paths', nargs='+', help='Paths to PDF files')
    
    # Portfolio recommendations command
    portfolio_parser = subparsers.add_parser('recommend', help='Generate portfolio recommendations')
    portfolio_parser.add_argument(
        '--assets',
        nargs='+',
        help='Specific asset symbols to analyze (optional)'
    )
    
    # Market overview command
    subparsers.add_parser('market', help='Display market overview')
    
    # Stock variation command
    variation_parser = subparsers.add_parser(
        'variation',
        help='Show percentage variation for a list of stocks across multiple time horizons'
    )
    variation_parser.add_argument(
        '--tickers',
        nargs='+',
        default=None,
        help=(
            'Stock ticker symbols to analyse '
            '(default: ABBV APH CRSP KMB KMI PLD VALE)'
        )
    )
    variation_parser.add_argument(
        '--sort-by',
        default='1M',
        choices=['1D', '5D', '1M', '3M', '6M', 'YTD', '1Y'],
        help='Column to sort the results by in descending order (default: 1M)'
    )

    # Full analysis command
    full_parser = subparsers.add_parser('analyze', help='Run full analysis')
    full_parser.add_argument(
        '--pdfs',
        nargs='+',
        help='PDF files to process (optional)'
    )
    
    args = parser.parse_args()
    
    # Initialize advisor
    advisor = InvestmentAdvisor(args.config)
    
    # Execute command
    if args.command == 'process-pdf':
        advisor.process_pdf(args.pdf_path)
    elif args.command == 'compare-funds':
        advisor.compare_funds(args.pdf_paths)
    elif args.command == 'recommend':
        advisor.generate_portfolio_recommendations(args.assets)
    elif args.command == 'market':
        advisor.get_market_overview()
    elif args.command == 'variation':
        advisor.get_stock_variation_summary(args.tickers, args.sort_by)
    elif args.command == 'analyze':
        advisor.run_full_analysis(args.pdfs)
    else:
        # Default: run full analysis with any PDFs in current directory
        pdf_files = list(Path('.').glob('*.pdf'))
        if pdf_files:
            print(f"Found {len(pdf_files)} PDF file(s)")
        advisor.run_full_analysis([str(p) for p in pdf_files] if pdf_files else None)


if __name__ == '__main__':
    main()
