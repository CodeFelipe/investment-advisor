#!/usr/bin/env python
"""
Example script demonstrating the Investment Advisor System.

This script shows how to use the system programmatically without the CLI.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src import (
    PDFProcessor,
    APIManager,
    FundAnalyzer,
    PortfolioOptimizer,
    UserProfile
)


def example_pdf_extraction():
    """Example: Extract data from an APV fund PDF."""
    print("\n" + "="*60)
    print("EXAMPLE 1: PDF Extraction")
    print("="*60 + "\n")
    
    processor = PDFProcessor()
    
    # Check if sample PDF exists
    pdf_path = "Revista Consolidada Diciembre 2025 - Serie A (1).pdf"
    if not Path(pdf_path).exists():
        print(f"Sample PDF not found: {pdf_path}")
        print("Please provide a PDF path to test extraction.")
        return None
    
    # Extract fund data
    fund = processor.extract_fund_data(pdf_path)
    
    if fund:
        print(f"✓ Successfully extracted fund: {fund.name}")
        print(f"  Type: {fund.fund_type}")
        print(f"  Stocks: {fund.asset_composition.stocks}%")
        print(f"  Bonds: {fund.asset_composition.bonds}%")
        print(f"  Total Fees: {fund.administrative_commission + fund.insurance_premium}%")
        return fund
    else:
        print("✗ Failed to extract fund data")
        return None


def example_fund_analysis(fund):
    """Example: Analyze and score a fund."""
    if not fund:
        print("\nSkipping fund analysis (no fund data)")
        return
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Fund Analysis")
    print("="*60 + "\n")
    
    analyzer = FundAnalyzer()
    
    # Score the fund
    score = analyzer.score_fund(fund)
    print(f"Fund Score: {score:.2f}/100")
    
    # Recommend fund type for different profiles
    print("\nRecommended fund types:")
    print(f"  Conservative, 3 years: Type {analyzer.recommend_fund_type('conservative', 3)}")
    print(f"  Moderate, 5 years: Type {analyzer.recommend_fund_type('moderate', 5)}")
    print(f"  Aggressive, 10 years: Type {analyzer.recommend_fund_type('aggressive', 10)}")
    
    # Analyze allocation fit
    target_allocation = {'stocks': 75, 'bonds': 15, 'cash': 10}
    fit = analyzer.analyze_allocation_fit(fund, target_allocation)
    print(f"\nAllocation Fit Score: {fit['fit_score']:.2f}/100")
    print(f"Recommendation: {fit['recommendation']}")


def example_user_profile():
    """Example: Create a user profile."""
    print("\n" + "="*60)
    print("EXAMPLE 3: User Profile")
    print("="*60 + "\n")
    
    # Create user profile matching the requirement
    profile = UserProfile(
        initial_capital=1500000,  # 1.5M CLP
        monthly_contribution=200,  # 200 USD
        time_horizon=5,
        risk_tolerance='aggressive',
        target_stocks=75,
        target_crypto=17.5,
        target_bonds=7.5,
        markets=['US', 'Global']
    )
    
    print("User Profile Created:")
    print(f"  Initial Capital: ${profile.initial_capital:,.0f} CLP")
    print(f"  Monthly Contribution: ${profile.monthly_contribution} USD")
    print(f"  Time Horizon: {profile.time_horizon} years")
    print(f"  Risk Tolerance: {profile.risk_tolerance}")
    print(f"  Target Allocation:")
    print(f"    - Stocks: {profile.target_stocks}%")
    print(f"    - Crypto: {profile.target_crypto}%")
    print(f"    - Bonds: {profile.target_bonds}%")
    
    return profile


def example_portfolio_generation():
    """Example: Generate portfolio recommendations."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Portfolio Generation")
    print("="*60 + "\n")
    
    # Initialize components
    api_manager = APIManager()
    optimizer = PortfolioOptimizer(api_manager, min_position_size=2.0)
    
    # Create user profile
    profile = UserProfile(
        initial_capital=1500000,
        monthly_contribution=200,
        time_horizon=5,
        risk_tolerance='aggressive',
        target_stocks=75,
        target_crypto=17.5,
        target_bonds=7.5,
        markets=['US']
    )
    
    print("Note: Portfolio generation requires internet access for API calls.")
    print("In this sandboxed environment, API calls may be limited.")
    print("\nGenerating recommendations...")
    
    # Generate recommendations
    # Note: This will fail if internet access is not available
    try:
        portfolio = optimizer.generate_recommendations(profile)
        
        if portfolio.recommendations:
            print(f"\n✓ Generated {len(portfolio.recommendations)} recommendations")
            print(f"Portfolio Score: {portfolio.total_score:.2f}/100\n")
            
            for rec in portfolio.recommendations[:3]:  # Show first 3
                print(f"{rec.asset.symbol} - {rec.asset.name}")
                print(f"  Allocation: {rec.allocation_percentage:.2f}%")
                print(f"  Score: {rec.score:.2f}/100")
                print(f"  Reasoning: {rec.reasoning}\n")
        else:
            print("✗ No recommendations generated (API access may be limited)")
    except Exception as e:
        print(f"✗ Error generating portfolio: {e}")
        print("This is expected in environments with limited internet access.")


def main():
    """Run all examples."""
    print("\n" + "="*60)
    print("INVESTMENT ADVISOR SYSTEM - EXAMPLES")
    print("="*60)
    
    # Example 1: PDF Extraction
    fund = example_pdf_extraction()
    
    # Example 2: Fund Analysis
    example_fund_analysis(fund)
    
    # Example 3: User Profile
    example_user_profile()
    
    # Example 4: Portfolio Generation
    example_portfolio_generation()
    
    print("\n" + "="*60)
    print("EXAMPLES COMPLETED")
    print("="*60 + "\n")
    
    print("For more information, see:")
    print("  - README.md for usage instructions")
    print("  - main.py for CLI interface")
    print("  - tests/ for unit tests")


if __name__ == '__main__':
    main()
