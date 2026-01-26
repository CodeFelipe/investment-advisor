"""
Tests for PDF processor.
"""
import pytest
import os
from src.pdf_processor import PDFProcessor
from src.data_models import APVFund


def test_pdf_processor_initialization():
    """Test PDF processor initialization."""
    processor = PDFProcessor()
    assert processor.fund_types == ["A", "B", "C", "D", "E"]


def test_extract_fund_type():
    """Test fund type extraction."""
    processor = PDFProcessor()
    
    text1 = "Serie A - Fondo Conservador"
    assert processor._extract_fund_type(text1) == "A"
    
    text2 = "Tipo E - Fondo Agresivo"
    assert processor._extract_fund_type(text2) == "E"
    
    text3 = "Fondo C de Renta Mixta"
    assert processor._extract_fund_type(text3) == "C"


def test_extract_commission():
    """Test commission extraction."""
    processor = PDFProcessor()
    
    text = "Comisión Administrativa: 0.95%"
    commission = processor._extract_commission(text, [])
    assert commission == 0.95


def test_extract_insurance_premium():
    """Test insurance premium extraction."""
    processor = PDFProcessor()
    
    text = "Prima de Seguro: 0.15%"
    premium = processor._extract_insurance_premium(text, [])
    assert premium == 0.15


def test_search_tables_for_value():
    """Test table value search."""
    processor = PDFProcessor()
    
    tables = [
        [['Comision', '0.95%'], ['Seguro', '0.15%']],
        [['Acciones', '70%'], ['Bonos', '30%']]
    ]
    
    value = processor._search_tables_for_value(tables, ['comision'])
    assert value == 0.95


def test_extract_fund_name():
    """Test fund name extraction."""
    processor = PDFProcessor()
    
    text = "Fondo Capital Moderado Serie A"
    name = processor._extract_fund_name(text)
    assert "Capital Moderado" in name or "Fondo" in name


# Note: Full PDF extraction test would require an actual PDF file
# This is tested in integration tests or with the actual PDF sample
