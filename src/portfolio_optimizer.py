"""
Portfolio optimizer for generating personalized investment recommendations.
"""
from typing import List, Dict, Optional
import numpy as np
import pandas as pd
from datetime import datetime

from .data_models import (
    UserProfile, Investment, PortfolioRecommendation, 
    PortfolioAllocation
)
from .api_manager import APIManager


class PortfolioOptimizer:
    """Generate and optimize portfolio recommendations."""
    
    def __init__(self, api_manager: APIManager, min_position_size: float = 2.0):
        self.api_manager = api_manager
        self.min_position_size = min_position_size
        
        # Default investment universe
        self.default_stocks = [
            'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA',  # US Tech
            'JNJ', 'PG', 'KO', 'PFE',  # US Defensive
            'VTI', 'VOO',  # US Market ETFs
        ]
        
        self.default_etfs = [
            'VTI', 'VOO', 'QQQ',  # US Market
            'VEA', 'VWO',  # International
            'BND', 'AGG',  # Bonds
        ]
        
        self.default_crypto = [
            'bitcoin', 'ethereum', 'cardano'
        ]
    
    def generate_recommendations(
        self, 
        user_profile: UserProfile,
        custom_assets: Optional[List[str]] = None
    ) -> PortfolioAllocation:
        """
        Generate personalized portfolio recommendations.
        
        Args:
            user_profile: User's investment profile
            custom_assets: Optional list of specific assets to consider
            
        Returns:
            PortfolioAllocation with recommendations
        """
        recommendations = []
        
        # Determine asset universe based on profile
        assets_to_analyze = self._build_asset_universe(user_profile, custom_assets)
        
        # Score each asset
        scored_assets = []
        for asset in assets_to_analyze:
            score = self._score_asset(asset, user_profile)
            if score > 0:
                scored_assets.append((asset, score))
        
        # Sort by score
        scored_assets.sort(key=lambda x: x[1], reverse=True)
        
        # Allocate portfolio based on target allocations
        allocations = self._allocate_portfolio(
            scored_assets,
            user_profile
        )
        
        # Create recommendations
        for asset, allocation, score in allocations:
            reasoning = self._generate_reasoning(asset, score, user_profile)
            
            rec = PortfolioRecommendation(
                asset=asset,
                allocation_percentage=allocation,
                reasoning=reasoning,
                score=score
            )
            recommendations.append(rec)
        
        # Calculate portfolio metrics
        total_score = sum(r.score * r.allocation_percentage for r in recommendations) / 100
        
        portfolio = PortfolioAllocation(
            user_profile=user_profile,
            recommendations=recommendations,
            total_score=round(total_score, 2),
            rebalancing_date=datetime.now()
        )
        
        return portfolio
    
    def _build_asset_universe(
        self, 
        user_profile: UserProfile,
        custom_assets: Optional[List[str]] = None
    ) -> List[Investment]:
        """Build the universe of assets to consider."""
        assets = []
        
        if custom_assets:
            # Use custom asset list
            for symbol in custom_assets:
                asset = self.api_manager.get_stock_data(symbol)
                if asset:
                    assets.append(asset)
        else:
            # Use default universe based on profile
            
            # Add stocks
            if user_profile.target_stocks > 0:
                for symbol in self.default_stocks:
                    asset = self.api_manager.get_stock_data(symbol)
                    if asset:
                        assets.append(asset)
            
            # Add ETFs
            for symbol in self.default_etfs:
                asset = self.api_manager.get_etf_data(symbol)
                if asset:
                    assets.append(asset)
            
            # Add crypto
            if user_profile.target_crypto > 0:
                for crypto_id in self.default_crypto:
                    asset = self.api_manager.get_crypto_data(crypto_id)
                    if asset:
                        assets.append(asset)
        
        return assets
    
    def _score_asset(self, asset: Investment, user_profile: UserProfile) -> float:
        """
        Score an asset based on user profile and market data (0-100).
        
        Args:
            asset: Investment to score
            user_profile: User's investment profile
            
        Returns:
            Score from 0-100
        """
        score = 50  # Base score
        
        # Get historical data
        hist_data = self.api_manager.get_historical_data(asset.symbol)
        
        if hist_data:
            returns = hist_data['returns']
            volatility = hist_data['volatility']
            
            # Score based on returns
            if returns > 20:
                score += 20
            elif returns > 10:
                score += 15
            elif returns > 5:
                score += 10
            elif returns > 0:
                score += 5
            else:
                score -= 10
            
            # Adjust for risk tolerance
            if user_profile.risk_tolerance == 'aggressive':
                # Prefer higher returns, tolerate higher volatility
                if returns > 15:
                    score += 10
                if volatility > 0.3:
                    score -= 5  # Still penalize extreme volatility
            elif user_profile.risk_tolerance == 'conservative':
                # Prefer lower volatility
                if volatility < 0.15:
                    score += 15
                elif volatility < 0.25:
                    score += 10
                else:
                    score -= 10
            else:  # moderate
                # Balance
                if 0.15 <= volatility <= 0.25:
                    score += 10
        
        # Asset type preference based on target allocation
        if asset.asset_type == 'stocks' and user_profile.target_stocks > 60:
            score += 10
        elif asset.asset_type == 'crypto' and user_profile.target_crypto > 10:
            score += 10
        elif asset.asset_type == 'bonds' and user_profile.target_bonds > 20:
            score += 10
        
        # Ensure score is in valid range
        return max(0, min(100, score))
    
    def _allocate_portfolio(
        self,
        scored_assets: List[tuple],
        user_profile: UserProfile
    ) -> List[tuple]:
        """
        Allocate portfolio across assets based on scores and constraints.
        
        Returns:
            List of (asset, allocation_percentage, score) tuples
        """
        allocations = []
        
        # Group assets by type
        assets_by_type = {
            'stocks': [],
            'etf': [],
            'crypto': [],
            'bonds': []
        }
        
        for asset, score in scored_assets:
            asset_type = asset.asset_type
            if asset_type in assets_by_type:
                assets_by_type[asset_type].append((asset, score))
        
        # Determine target allocations by type
        targets = {
            'stocks': user_profile.target_stocks,
            'etf': max(0, user_profile.target_stocks - 20),  # ETFs can substitute stocks
            'crypto': user_profile.target_crypto,
            'bonds': user_profile.target_bonds
        }
        
        # Allocate within each type
        for asset_type, target_pct in targets.items():
            if target_pct == 0:
                continue
            
            type_assets = assets_by_type.get(asset_type, [])
            if not type_assets:
                continue
            
            # Take top assets for this type (limit to 5 per type)
            top_assets = type_assets[:5]
            
            # Allocate proportionally by score
            total_score = sum(score for _, score in top_assets)
            if total_score == 0:
                continue
            
            for asset, score in top_assets:
                # Allocate based on score weight within this type
                weight = score / total_score
                allocation = target_pct * weight
                
                # Ensure minimum allocation (configurable)
                if allocation < self.min_position_size:
                    allocation = self.min_position_size
                
                allocations.append((asset, allocation, score))
        
        # Normalize allocations to sum to 100%
        total_allocation = sum(alloc for _, alloc, _ in allocations)
        if total_allocation > 0:
            normalized = [
                (asset, (alloc / total_allocation) * 100, score)
                for asset, alloc, score in allocations
            ]
            return normalized
        else:
            # No valid allocations found - return empty list
            return []
    
    def _generate_reasoning(
        self,
        asset: Investment,
        score: float,
        user_profile: UserProfile
    ) -> str:
        """Generate reasoning for recommendation."""
        reasons = []
        
        # Get historical data
        hist_data = self.api_manager.get_historical_data(asset.symbol)
        
        if hist_data:
            returns = hist_data['returns']
            volatility = hist_data['volatility']
            
            if returns > 10:
                reasons.append(f"Strong {hist_data['period']} return of {returns:.1f}%")
            elif returns > 0:
                reasons.append(f"Positive {hist_data['period']} return of {returns:.1f}%")
            
            if volatility < 0.2:
                reasons.append("Low volatility profile")
            elif volatility < 0.3:
                reasons.append("Moderate volatility")
            else:
                reasons.append("High volatility - suitable for aggressive investors")
        
        # Asset type reasoning
        if asset.asset_type == 'etf':
            reasons.append("Diversified ETF exposure")
        elif asset.asset_type == 'crypto':
            reasons.append("High growth potential crypto asset")
        elif asset.asset_type == 'stocks':
            reasons.append("Individual stock selection")
        
        # Risk tolerance fit
        if user_profile.risk_tolerance == 'aggressive' and score > 70:
            reasons.append("Aligned with aggressive risk profile")
        elif user_profile.risk_tolerance == 'conservative' and score > 60:
            reasons.append("Suitable for conservative investors")
        
        if not reasons:
            reasons.append("Balanced investment option")
        
        return "; ".join(reasons)
    
    def generate_rebalancing_report(
        self,
        current_portfolio: PortfolioAllocation,
        current_values: Dict[str, float]
    ) -> Dict:
        """
        Generate rebalancing suggestions based on current portfolio.
        
        Args:
            current_portfolio: Current portfolio allocation
            current_values: Dictionary of current asset values {symbol: value}
            
        Returns:
            Dictionary with rebalancing suggestions
        """
        suggestions = []
        
        total_value = sum(current_values.values())
        
        for rec in current_portfolio.recommendations:
            symbol = rec.asset.symbol
            target_pct = rec.allocation_percentage
            
            if symbol in current_values:
                current_value = current_values[symbol]
                current_pct = (current_value / total_value) * 100
                
                diff = target_pct - current_pct
                
                if abs(diff) > 5:  # Rebalance if difference > 5%
                    action = "BUY" if diff > 0 else "SELL"
                    amount = abs(diff) / 100 * total_value
                    
                    suggestions.append({
                        'symbol': symbol,
                        'action': action,
                        'current_pct': round(current_pct, 2),
                        'target_pct': round(target_pct, 2),
                        'difference': round(diff, 2),
                        'amount': round(amount, 2)
                    })
        
        return {
            'rebalancing_needed': len(suggestions) > 0,
            'suggestions': suggestions,
            'total_portfolio_value': total_value
        }
    
    def export_recommendations(self, portfolio: PortfolioAllocation, output_path: str):
        """Export recommendations to JSON file."""
        import json
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(portfolio.model_dump(), f, indent=2, default=str, ensure_ascii=False)
