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

### 2. **Procesamiento de Documentos Web**
- Extracción de contenido desde páginas web
- Análisis de documentos de políticas de bonos y fondos
- Capacidades incluyen:
  - Extracción de texto limpio y estructurado
  - Identificación de encabezados y jerarquía de documento
  - Extracción de metadatos (título, descripción, etc.)
  - Búsqueda de patrones con soporte de expresiones regulares
  - Exportación a formato de texto
  - Análisis de enlaces y estructura de página

### 3. **Integración con APIs Financieras**
- **yfinance**: Precios de acciones y ETFs
- **Alpha Vantage**: Datos históricos y cotizaciones
- **CoinGecko**: Datos de criptomonedas
- Información de mercados globales
- Datos históricos y métricas de rendimiento

### 4. **Motor de Análisis de Inversiones**
- Análisis de perfil de usuario:
  - Capital inicial: $1.5M CLP
  - Contribución mensual: $200 USD
  - Horizonte temporal: Largo plazo (5+ años)
  - Tolerancia al riesgo: Agresivo (70-80% acciones, 15-20% crypto, 5-10% bonos)
- Evaluación y puntuación de activos
- Comparación de fondos APV

### 5. **Sistema de Recomendaciones**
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

#### 3. Procesar Documento Web

```bash
python main.py process-url "https://documents.example.com/legal-general-bonus-policy"
```

Este comando:
- Descarga y analiza el contenido de la página web
- Extrae metadatos, encabezados y texto estructurado
- Identifica enlaces y estructura del documento
- Exporta el contenido a un archivo de texto

#### 4. Generar Recomendaciones de Portafolio

```bash
python main.py recommend
```

Con activos específicos:
```bash
python main.py recommend --assets AAPL MSFT GOOGL BTC ETH
```

#### 5. Ver Panorama de Mercado

```bash
python main.py market
```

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
│   ├── web_scraper.py    # Extracción de contenido web
│   ├── api_manager.py    # Gestión de APIs financieras
│   ├── fund_analyzer.py  # Análisis de fondos APV
│   └── portfolio_optimizer.py  # Motor de optimización
│
├── tests/                # Tests unitarios
│   ├── test_data_models.py
│   ├── test_pdf_processor.py
│   ├── test_web_scraper.py
│   └── test_fund_analyzer.py
│
└── output/               # Directorio para outputs (creado automáticamente)
    ├── fund_*.json      # Datos extraídos de fondos
    ├── web_content_*.txt # Contenido extraído de páginas web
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
