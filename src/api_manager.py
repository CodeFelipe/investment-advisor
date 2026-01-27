"""
API Manager for integrating with multiple financial data sources.
"""
import os
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import requests
import yfinance as yf
from alpha_vantage.timeseries import TimeSeries
from dotenv import load_dotenv

from .data_models import Investment

# Load environment variables
load_dotenv()


class APIManager:
    """Manage connections to multiple financial APIs."""
    
    def __init__(self):
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_API_KEY', '')
        self.coingecko_key = os.getenv('COINGECKO_API_KEY', '')
        
        # Initialize API clients
        if self.alpha_vantage_key:
            self.av_ts = TimeSeries(key=self.alpha_vantage_key, output_format='pandas')
        else:
            self.av_ts = None
    
    def get_stock_data(self, symbol: str, use_yfinance: bool = True) -> Optional[Investment]:
        """
        Get stock data using yfinance or Alpha Vantage.
        
        Args:
            symbol: Stock ticker symbol
            use_yfinance: If True, use yfinance (default), else use Alpha Vantage
            
        Returns:
            Investment object with stock data or None
        """
        try:
            if use_yfinance:
                return self._get_stock_yfinance(symbol)
            elif self.av_ts:
                return self._get_stock_alphavantage(symbol)
            else:
                print("No API available for stock data")
                return None
        except Exception as e:
            print(f"Error getting stock data for {symbol}: {e}")
            return None
    
    def _get_stock_yfinance(self, symbol: str) -> Optional[Investment]:
        """Get stock data using yfinance."""
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        if not info or 'currentPrice' not in info:
            # Try getting recent history
            hist = ticker.history(period='1d')
            if hist.empty:
                return None
            current_price = hist['Close'].iloc[-1]
            name = symbol
        else:
            current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
            name = info.get('longName', info.get('shortName', symbol))
        
        return Investment(
            symbol=symbol,
            name=name,
            asset_type='stocks',
            current_price=float(current_price),
            currency='USD',
            market='US'
        )
    
    def _get_stock_alphavantage(self, symbol: str) -> Optional[Investment]:
        """Get stock data using Alpha Vantage."""
        try:
            data, meta_data = self.av_ts.get_quote_endpoint(symbol=symbol)
            
            return Investment(
                symbol=symbol,
                name=symbol,  # Alpha Vantage doesn't provide full name in quote
                asset_type='stocks',
                current_price=float(data['05. price'].iloc[0]),
                currency='USD',
                market='US'
            )
        except Exception as e:
            print(f"Error with Alpha Vantage: {e}")
            return None
    
    def get_etf_data(self, symbol: str) -> Optional[Investment]:
        """Get ETF data using yfinance."""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            if not info:
                return None
            
            current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
            if current_price == 0:
                hist = ticker.history(period='1d')
                if not hist.empty:
                    current_price = hist['Close'].iloc[-1]
            
            return Investment(
                symbol=symbol,
                name=info.get('longName', info.get('shortName', symbol)),
                asset_type='etf',
                current_price=float(current_price),
                currency=info.get('currency', 'USD'),
                market='US'
            )
        except Exception as e:
            print(f"Error getting ETF data for {symbol}: {e}")
            return None
    
    def get_crypto_data(self, crypto_id: str) -> Optional[Investment]:
        """
        Get cryptocurrency data from CoinGecko.
        
        Args:
            crypto_id: Cryptocurrency ID (e.g., 'bitcoin', 'ethereum')
            
        Returns:
            Investment object with crypto data or None
        """
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price"
            params = {
                'ids': crypto_id,
                'vs_currencies': 'usd',
                'include_24hr_change': 'true'
            }
            
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            
            if crypto_id not in data:
                return None
            
            price = data[crypto_id]['usd']
            
            # Get more details
            detail_url = f"https://api.coingecko.com/api/v3/coins/{crypto_id}"
            try:
                detail_response = requests.get(detail_url)
                detail_response.raise_for_status()
                detail_data = detail_response.json()
            except Exception as e:
                print(f"Error getting crypto details for {crypto_id}: {e}")
                # Use basic data if details fail
                detail_data = {'symbol': crypto_id, 'name': crypto_id}
            
            return Investment(
                symbol=detail_data.get('symbol', crypto_id).upper(),
                name=detail_data.get('name', crypto_id),
                asset_type='crypto',
                current_price=float(price),
                currency='USD',
                market='Crypto'
            )
        except Exception as e:
            print(f"Error getting crypto data for {crypto_id}: {e}")
            return None
    
    def get_historical_data(self, symbol: str, period: str = '1y') -> Optional[Dict]:
        """
        Get historical price data for an asset.
        
        Args:
            symbol: Asset symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            
        Returns:
            Dictionary with historical data or None
        """
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            
            if hist.empty:
                return None
            
            return {
                'symbol': symbol,
                'period': period,
                'data': hist,
                'returns': self._calculate_returns(hist),
                'volatility': self._calculate_volatility(hist)
            }
        except Exception as e:
            print(f"Error getting historical data for {symbol}: {e}")
            return None
    
    def _calculate_returns(self, hist_data) -> float:
        """Calculate total returns from historical data."""
        if hist_data.empty or len(hist_data) < 2:
            return 0.0
        
        start_price = hist_data['Close'].iloc[0]
        end_price = hist_data['Close'].iloc[-1]
        
        return ((end_price - start_price) / start_price) * 100
    
    def _calculate_volatility(self, hist_data) -> float:
        """Calculate annualized volatility from historical data."""
        if hist_data.empty or len(hist_data) < 2:
            return 0.0
        
        returns = hist_data['Close'].pct_change().dropna()
        return float(returns.std() * (252 ** 0.5))  # Annualized
    
    def search_assets(self, query: str, asset_type: str = 'stocks') -> List[Dict]:
        """
        Search for assets by name or symbol.
        
        Args:
            query: Search query
            asset_type: Type of asset to search for
            
        Returns:
            List of matching assets
        """
        results = []
        
        if asset_type == 'stocks' or asset_type == 'etf':
            # For stocks/ETFs, try to get info
            try:
                ticker = yf.Ticker(query)
                info = ticker.info
                if info and 'symbol' in info:
                    results.append({
                        'symbol': info.get('symbol', query),
                        'name': info.get('longName', info.get('shortName', '')),
                        'type': asset_type
                    })
            except:
                pass
        
        elif asset_type == 'crypto':
            # Search cryptocurrencies
            try:
                url = "https://api.coingecko.com/api/v3/search"
                params = {'query': query}
                response = requests.get(url, params=params)
                data = response.json()
                
                for coin in data.get('coins', [])[:10]:  # Limit to 10 results
                    results.append({
                        'symbol': coin['symbol'].upper(),
                        'name': coin['name'],
                        'id': coin['id'],
                        'type': 'crypto'
                    })
            except Exception as e:
                print(f"Error searching crypto: {e}")
        
        return results
    
    def get_market_data(self) -> Dict:
        """Get general market data and indices."""
        indices = {
            '^GSPC': 'S&P 500',
            '^DJI': 'Dow Jones',
            '^IXIC': 'NASDAQ',
            '^VIX': 'VIX (Volatility Index)',
        }
        
        market_data = {}
        
        for symbol, name in indices.items():
            try:
                ticker = yf.Ticker(symbol)
                hist = ticker.history(period='1d')
                if not hist.empty:
                    market_data[name] = {
                        'symbol': symbol,
                        'price': float(hist['Close'].iloc[-1]),
                        'change': float(hist['Close'].pct_change().iloc[-1] * 100)
                    }
            except Exception as e:
                print(f"Error getting data for {symbol}: {e}")
        
        return market_data
