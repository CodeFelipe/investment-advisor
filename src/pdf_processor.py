"""
PDF processor for extracting APV fund data from Chilean fund documents.
"""
import re
import pdfplumber
from pathlib import Path
from typing import Optional, Dict, List
from datetime import datetime

from .data_models import APVFund, AssetComposition, HistoricalReturns, RiskMetrics


class PDFProcessor:
    """Extract and parse APV fund data from PDF documents."""
    
    def __init__(self):
        self.fund_types = ["A", "B", "C", "D", "E"]
        
    def extract_fund_data(self, pdf_path: str) -> Optional[APVFund]:
        """
        Extract complete fund data from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            APVFund object with extracted data or None if extraction fails
        """
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = self._extract_text(pdf)
                tables = self._extract_tables(pdf)
                
                fund_data = {
                    'name': self._extract_fund_name(text),
                    'fund_type': self._extract_fund_type(text),
                    'administrative_commission': self._extract_commission(text, tables),
                    'insurance_premium': self._extract_insurance_premium(text, tables),
                    'asset_composition': self._extract_asset_composition(text, tables),
                    'historical_returns': self._extract_historical_returns(text, tables),
                    'risk_metrics': self._extract_risk_metrics(text, tables),
                    'strategy_description': self._extract_strategy(text),
                    'extracted_date': datetime.now()
                }
                
                return APVFund(**fund_data)
        except Exception as e:
            print(f"Error extracting fund data: {e}")
            return None
    
    def _extract_text(self, pdf) -> str:
        """Extract all text from PDF pages."""
        text = ""
        for page in pdf.pages:
            text += page.extract_text() or ""
        return text
    
    def _extract_tables(self, pdf) -> List[List[List[str]]]:
        """Extract all tables from PDF pages."""
        tables = []
        for page in pdf.pages:
            page_tables = page.extract_tables()
            if page_tables:
                tables.extend(page_tables)
        return tables
    
    def _extract_fund_name(self, text: str) -> str:
        """Extract fund name from text."""
        # Look for common patterns in Chilean fund documents
        patterns = [
            r'Fondo\s+([A-Z][^\n]+)',
            r'Nombre[:\s]+([^\n]+)',
            r'Serie\s+([A-E][^\n]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Clean up the name
                name = re.sub(r'\s+', ' ', name)
                return name
        
        return "Unknown Fund"
    
    def _extract_fund_type(self, text: str) -> str:
        """Extract fund type (A, B, C, D, E)."""
        # Look for fund type indicators
        patterns = [
            r'Serie\s+([A-E])\b',
            r'Tipo\s+([A-E])\b',
            r'Fondo\s+([A-E])\b',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                fund_type = match.group(1).upper()
                if fund_type in self.fund_types:
                    return fund_type
        
        return "A"  # Default to type A
    
    def _extract_commission(self, text: str, tables: List) -> float:
        """Extract administrative commission percentage."""
        # Look for commission in text
        patterns = [
            r'Comisi[óo]n\s+Administrativa[:\s]+([0-9.,]+)\s*%',
            r'Comisi[óo]n[:\s]+([0-9.,]+)\s*%',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).replace(',', '.')
                return float(value)
        
        # Look in tables
        commission = self._search_tables_for_value(tables, ['comision', 'administrativa'], '%')
        if commission:
            return commission
        
        return 0.0
    
    def _extract_insurance_premium(self, text: str, tables: List) -> float:
        """Extract insurance premium percentage."""
        patterns = [
            r'Prima\s+de\s+Seguro[:\s]+([0-9.,]+)\s*%',
            r'Seguro[:\s]+([0-9.,]+)\s*%',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                value = match.group(1).replace(',', '.')
                return float(value)
        
        # Look in tables
        premium = self._search_tables_for_value(tables, ['prima', 'seguro'], '%')
        if premium:
            return premium
        
        return 0.0
    
    def _extract_asset_composition(self, text: str, tables: List) -> AssetComposition:
        """Extract asset allocation percentages."""
        composition = {
            'stocks': 0.0,
            'bonds': 0.0,
            'cash': 0.0,
            'other': 0.0
        }
        
        # Keywords for each asset type
        keywords = {
            'stocks': ['renta variable', 'acciones', 'equity', 'stocks'],
            'bonds': ['renta fija', 'bonos', 'bonds', 'fixed income'],
            'cash': ['efectivo', 'cash', 'liquidez', 'money market'],
        }
        
        # Search in tables first (more reliable)
        for table in tables:
            for row in table:
                if not row:
                    continue
                row_text = ' '.join(str(cell).lower() for cell in row if cell)
                
                for asset_type, asset_keywords in keywords.items():
                    if any(keyword in row_text for keyword in asset_keywords):
                        # Look for percentage in the row
                        for cell in row:
                            if cell:
                                # More restrictive pattern to avoid invalid numbers
                                match = re.search(r'(\d+(?:[.,]\d+)?)\s*%?', str(cell))
                                if match:
                                    try:
                                        value = float(match.group(1).replace(',', '.'))
                                        if 0 <= value <= 100:
                                            composition[asset_type] = value
                                            break
                                    except ValueError:
                                        continue
        
        # Ensure total is close to 100
        total = sum(composition.values())
        if total < 95:  # If we didn't find all allocations
            composition['other'] = 100 - total
        
        return AssetComposition(**composition)
    
    def _extract_historical_returns(self, text: str, tables: List) -> HistoricalReturns:
        """Extract historical return data."""
        returns = {
            'one_year': None,
            'three_year': None,
            'five_year': None,
            'ten_year': None
        }
        
        # Keywords for time periods
        period_patterns = {
            'one_year': [r'1\s*a[ñn]o', r'12\s*meses', r'1\s*year'],
            'three_year': [r'3\s*a[ñn]os', r'36\s*meses', r'3\s*years'],
            'five_year': [r'5\s*a[ñn]os', r'60\s*meses', r'5\s*years'],
            'ten_year': [r'10\s*a[ñn]os', r'120\s*meses', r'10\s*years'],
        }
        
        # Search in tables
        for table in tables:
            for row in table:
                if not row:
                    continue
                row_text = ' '.join(str(cell).lower() for cell in row if cell)
                
                for period, patterns in period_patterns.items():
                    if any(re.search(pattern, row_text, re.IGNORECASE) for pattern in patterns):
                        # Look for percentage in the row
                        for cell in row:
                            if cell:
                                match = re.search(r'(-?[0-9.,]+)\s*%?', str(cell))
                                if match:
                                    try:
                                        value = float(match.group(1).replace(',', '.'))
                                        if -100 <= value <= 1000:  # Reasonable range
                                            returns[period] = value
                                            break
                                    except ValueError:
                                        continue
        
        return HistoricalReturns(**returns)
    
    def _extract_risk_metrics(self, text: str, tables: List) -> RiskMetrics:
        """Extract risk and volatility metrics."""
        metrics = {
            'volatility': None,
            'sharpe_ratio': None,
            'max_drawdown': None,
            'beta': None
        }
        
        # Search for volatility
        vol_match = re.search(r'Volatilidad[:\s]+([0-9.,]+)\s*%?', text, re.IGNORECASE)
        if vol_match:
            metrics['volatility'] = float(vol_match.group(1).replace(',', '.'))
        
        # Search for Sharpe ratio
        sharpe_match = re.search(r'Sharpe[:\s]+([0-9.,]+)', text, re.IGNORECASE)
        if sharpe_match:
            metrics['sharpe_ratio'] = float(sharpe_match.group(1).replace(',', '.'))
        
        return RiskMetrics(**metrics)
    
    def _extract_strategy(self, text: str) -> str:
        """Extract investment strategy description."""
        # Look for strategy section
        patterns = [
            r'Estrategia[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'Objetivo[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'Pol[íi]tica de Inversi[óo]n[:\s]+([^\n]+(?:\n(?!\n)[^\n]+)*)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                description = match.group(1).strip()
                # Limit to first 500 characters
                return description[:500]
        
        return "No strategy description available"
    
    def _search_tables_for_value(self, tables: List, keywords: List[str], suffix: str = '') -> Optional[float]:
        """Helper to search tables for a numeric value near keywords."""
        for table in tables:
            for row in table:
                if not row:
                    continue
                row_text = ' '.join(str(cell).lower() for cell in row if cell)
                
                if any(keyword in row_text for keyword in keywords):
                    for cell in row:
                        if cell:
                            match = re.search(r'([0-9.,]+)', str(cell))
                            if match:
                                try:
                                    return float(match.group(1).replace(',', '.'))
                                except ValueError:
                                    continue
        return None
    
    def export_to_json(self, fund: APVFund, output_path: str):
        """Export fund data to JSON file."""
        import json
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(fund.model_dump(), f, indent=2, default=str, ensure_ascii=False)
