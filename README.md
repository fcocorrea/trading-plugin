# strategy-results

Rama de documentación del repositorio `trading-research-framework`. Almacena el registro de las estrategias de trading evaluadas con el framework: qué se probó, cómo se definió cada estrategia y qué conclusiones se obtuvieron. No contiene el código del framework (motor, comandos, skills ni agentes), que está en la rama principal.

## Propósito

Mantener, separado del código, un historial consultable del trabajo de investigación. Sirve para:

1. Revisar qué hipótesis ya se evaluaron y evitar repetirlas.
2. Consultar las reglas, features y configuración de una estrategia concreta.
3. Comparar el desempeño de todas las estrategias bajo una misma metodología.

Todo el contenido es investigación y simulación sobre datos históricos. No constituye una recomendación de inversión.

## Estructura

```
docs/
├── strategy-results.md        informe general de todas las estrategias evaluadas
└── strategies/
    └── <nombre_estrategia>/   una carpeta por estrategia documentada
        ├── strategy.md
        ├── strategy.py
        ├── features.py
        ├── setup.yaml
        ├── research.md
        ├── test_strategy.py
        └── training/
            └── fwd_ret_*.yaml
```

## Qué información almacena

**Informe general (`docs/strategy-results.md`).** Documento único que resume todas las estrategias evaluadas hasta la fecha. Incluye una tabla comparativa con las métricas de cada una (ventanas de validación, número de operaciones, resultado neto, break-even, comparación con entradas aleatorias, Deflated Sharpe, entre otras), el detalle individual de cada estrategia y un anexo con la metodología y los criterios de evaluación.

**Carpetas de estrategia (`docs/strategies/<nombre>/`).** Documentación de una estrategia individual, cuyos resultados son rentables o inconclusos, pero con resultados positivos.

| Archivo | Contenido |
|---|---|
| `strategy.md` | Descripción de la estrategia, timeframes y features utilizadas |
| `strategy.py` | Reglas de entrada y salida |
| `features.py` | Cálculo de las features |
| `setup.yaml` | Setup versionado: universo, datos requeridos, mapa de la estrategia y modos de falla |
| `training/fwd_ret_*.yaml` | Configuración del label de retorno futuro usado en el entrenamiento |
| `test_strategy.py` | Pruebas de la estrategia |
| `research.md` | Hipótesis del experimento y conclusiones |

El nombre de cada carpeta indica el activo o la idea y el timeframe (por ejemplo, `gold_hma_trend_volume_4h`).

## Mercados y fuentes de datos

Las estrategias se evaluaron sobre criptomonedas (perpetuos de Binance USD-M), oro y EURUSD (Dukascopy, velas de 1 minuto) y el Nasdaq 100 CFD (MetaTrader 5, velas de 1 minuto).

## Alcance y límites

1. No todas las estrategias del informe tienen carpeta propia: aquí se documenta un subconjunto, y el informe general cubre el total.
2. Los registros completos de ejecución y los datos viven en workspaces locales de investigación y no están en este repositorio. El informe recoge sus cifras y conclusiones.
3. Cada estrategia tiene un estado asignado según los criterios del informe.

## Rama principal

Para el framework en sí (instalación, comandos, skills, agentes y metodología de trabajo), ver el README de la rama principal.
