# Investment Advisor System

Sistema inteligente de asesor de inversiones global con análisis automatizado de fondos APV, integración de datos financieros y recomendaciones personalizadas de portafolio.

## Características Principales

### 1. **Procesamiento de PDFs de Fondos APV**
- Extracción automática de datos desde documentos PDF de fondos chilenos
- Identificación de:
  - Nombre y tipo de fondo (A, B, C, D, E)
  - Comisiones administrativas y primas de seguro
  - Composición de activos (acciones, bonos, efectivo)
  - Rentabilidades históricas (1, 3, 5, 10 años)
  - Métricas de riesgo y volatilidad
  - Descripción de estrategia de inversión

### 2. **Integración con APIs Financieras**
- **yfinance**: Precios de acciones y ETFs
- **Alpha Vantage**: Datos históricos y cotizaciones
- **CoinGecko**: Datos de criptomonedas
- Información de mercados globales
- Datos históricos y métricas de rendimiento

### 3. **Motor de Análisis de Inversiones**
- Análisis de perfil de usuario:
  - Capital inicial: $1.5M CLP
  - Contribución mensual: $200 USD
  - Horizonte temporal: Largo plazo (5+ años)
  - Tolerancia al riesgo: Agresivo (70-80% acciones, 15-20% crypto, 5-10% bonos)
- Evaluación y puntuación de activos
- Comparación de fondos APV

### 4. **Sistema de Recomendaciones**
- Generación de portafolio personalizado
- Puntuación y ranking de inversiones
- Sugerencias de asignación óptima
- Comparativas de fondos APV
- Reportes de rebalanceo mensual

## Instalación

### Requisitos Previos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar el repositorio**
```bash
git clone https://github.com/CodeFelipe/investment-advisor.git
cd investment-advisor
```

2. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

3. **Configurar API keys** (opcional pero recomendado)
```bash
cp config/.env.example config/.env
# Editar config/.env con tus API keys
```

Para obtener API keys gratuitas:
- **Alpha Vantage**: https://www.alphavantage.co/support/#api-key
- **CoinGecko**: API gratuita disponible sin key

4. **Configurar perfil de usuario** (opcional)

Editar `config/config.yaml` para personalizar tu perfil de inversión.

## Uso

### Modo Básico: Análisis Completo

Ejecutar análisis completo con PDFs en el directorio actual:

```bash
python main.py
```

### Comandos Específicos

#### 1. Procesar un PDF de Fondo APV

```bash
python main.py process-pdf "path/to/fund.pdf"
```

Ejemplo con el PDF incluido:
```bash
python main.py process-pdf "Revista Consolidada Diciembre 2025 - Serie A (1).pdf"
```

#### 2. Comparar Múltiples Fondos

```bash
python main.py compare-funds fund1.pdf fund2.pdf fund3.pdf
```

#### 3. Generar Recomendaciones de Portafolio

```bash
python main.py recommend
```

Con activos específicos:
```bash
python main.py recommend --assets AAPL MSFT GOOGL BTC ETH
```

#### 4. Ver Panorama de Mercado

```bash
python main.py market
```

#### 5. Consultar Variación de Acciones

Muestra la variación porcentual de una lista de acciones en distintos horizontes de tiempo: **1D, 5D, 1M, 3M, 6M, YTD, 1Y**. La tabla se puede ordenar por cualquier columna.

Con la lista predeterminada (ABBV, APH, CRSP, KMB, KMI, PLD, VALE):
```bash
python main.py variation
```

Con tickers personalizados:
```bash
python main.py variation --tickers AAPL MSFT GOOGL AMZN
```

Ordenar por rentabilidad a 1 año:
```bash
python main.py variation --sort-by 1Y
```

**Ejemplo de salida:**
```
============================================================
Stock Variation Summary
Tickers: ABBV, APH, CRSP, KMB, KMI, PLD, VALE
============================================================

 Ticker                      Name      1D      5D      1M      3M      6M     YTD      1Y
   CRSP    CRISPR Therapeutics AG  +1.50%  +3.20% +12.50% +18.40%  +5.10% +10.20% +35.60%
    APH          Amphenol Corp  A  +0.80%  +2.10%  +8.30% +15.20% +22.40% +14.50% +28.90%
   ABBV         AbbVie Inc.        +0.30%  +1.50%  +5.20%  +9.80% +14.20%  +8.40% +18.30%
    KMI    Kinder Morgan Inc.      -0.10%  +0.80%  +3.40%  +7.10% +11.50%  +5.20% +14.80%
    PLD    Prologis Inc.           -0.50%  -1.20%  +1.80%  +4.50%  +6.30%  +3.10%  +9.20%
    KMB    Kimberly-Clark Corp     -0.20%  -0.90%  +0.50%  +2.10%  +3.80%  +1.40%  +6.50%
   VALE    Vale S.A.               -1.10%  -2.40%  -3.20%  -5.60%  -8.40%  -4.20%  -9.80%
```

> **Nota**: Los valores mostrados son ejemplos ilustrativos. Los datos reales se obtienen en tiempo real desde Yahoo Finance mediante yfinance. Si un ticker es inválido o no hay datos disponibles, la celda muestra `N/A`.

#### 6. Análisis Completo con PDFs Específicos

```bash
python main.py analyze --pdfs fund1.pdf fund2.pdf
```

## Estructura del Proyecto

```
investment-advisor/
├── main.py                 # Punto de entrada principal
├── requirements.txt        # Dependencias de Python
├── README.md              # Este archivo
│
├── config/                # Archivos de configuración
│   ├── config.yaml       # Configuración de perfil de usuario
│   └── .env.example      # Template para API keys
│
├── src/                  # Código fuente
│   ├── data_models.py    # Modelos de datos (Pydantic)
│   ├── pdf_processor.py  # Extracción de datos de PDFs
│   ├── api_manager.py    # Gestión de APIs financieras
│   ├── fund_analyzer.py  # Análisis de fondos APV
│   ├── portfolio_optimizer.py  # Motor de optimización
│   └── stock_variation.py      # Variación de acciones por horizonte temporal
│
├── tests/                # Tests unitarios
│   ├── test_data_models.py
│   ├── test_pdf_processor.py
│   ├── test_fund_analyzer.py
│   └── test_stock_variation.py
│
└── output/               # Directorio para outputs (creado automáticamente)
    ├── fund_*.json      # Datos extraídos de fondos
    ├── portfolio_*.json # Recomendaciones de portafolio
    └── *.csv            # Comparaciones y reportes
```

## Ejemplos de Salida

### 1. Análisis de Fondo APV

```
APV FUND ANALYSIS REPORT
========================

Fund: Consorcio Serie A
Type: A
Score: 78.50/100

FEES:
- Administrative Commission: 0.95%
- Insurance Premium: 0.15%
- Total Fees: 1.10%

ASSET ALLOCATION:
- Stocks: 20%
- Bonds: 70%
- Cash: 10%

HISTORICAL RETURNS:
- 1 Year: 8.5%
- 3 Years: 7.2%
- 5 Years: 6.8%
```

### 2. Recomendaciones de Portafolio

```
Portfolio Score: 82.45/100

Recommended Allocations:
========================

AAPL - Apple Inc.
  Type: stocks
  Allocation: 18.50%
  Current Price: $175.50 USD
  Score: 85.20/100
  Reasoning: Strong 1y return of 45.2%; Low volatility profile; Aligned with aggressive risk profile

BTC - Bitcoin
  Type: crypto
  Allocation: 15.00%
  Current Price: $98,500.00 USD
  Score: 78.50/100
  Reasoning: High growth potential crypto asset; High volatility - suitable for aggressive investors
```

## Tests

Ejecutar los tests unitarios:

```bash
pytest tests/
```

Con cobertura:

```bash
pytest tests/ --cov=src --cov-report=html
```

## Configuración del Perfil de Usuario

Editar `config/config.yaml`:

```yaml
user_profile:
  initial_capital_clp: 1500000  # Capital inicial en CLP
  monthly_contribution_usd: 200  # Contribución mensual en USD
  time_horizon_years: 5         # Horizonte de inversión
  risk_tolerance: "aggressive"  # conservative, moderate, aggressive
  
  target_allocation:
    stocks: 75      # % objetivo en acciones
    crypto: 17.5    # % objetivo en crypto
    bonds: 7.5      # % objetivo en bonos
```

## API Keys (Opcional)

Para funcionalidad completa, configurar en `config/.env`:

```bash
# Alpha Vantage (datos de acciones)
ALPHA_VANTAGE_API_KEY=your_key_here

# CoinGecko (opcional, tiene tier gratuito)
COINGECKO_API_KEY=your_key_here
```

**Nota**: El sistema funciona sin API keys usando yfinance y la API gratuita de CoinGecko.

## Dependencias Principales

- **pdfplumber**: Extracción de texto y tablas de PDFs
- **yfinance**: Datos financieros de Yahoo Finance
- **alpha-vantage**: API de datos de mercado
- **pandas/numpy**: Análisis de datos
- **pydantic**: Validación de modelos de datos
- **pypfopt**: Optimización de portafolio
- **requests**: Llamadas a APIs REST

## Roadmap

### Próximas Características
- [ ] Integración con más proveedores de fondos APV
- [ ] Dashboard web interactivo
- [ ] Backtesting de estrategias
- [ ] Alertas automáticas por email/SMS
- [ ] Machine Learning para predicciones
- [ ] Integración con brokers para ejecución automática

## Contribuir

Las contribuciones son bienvenidas. Por favor:

1. Fork el repositorio
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## Disclaimer

Este sistema es solo para fines educativos e informativos. No constituye asesoramiento financiero profesional. Siempre consulte con un asesor financiero certificado antes de tomar decisiones de inversión.

## Contacto

Para preguntas o sugerencias, por favor abrir un issue en GitHub.
