# trading — plugin de investigación cuantitativa

Un laboratorio de investigación multimercado para Claude Code, construido sobre el flujo de trabajo de *Machine Learning for Trading* (Stefan Jansen, 3.ª edición). Sirve para diseñar, validar y registrar investigación sobre datos históricos. **Solo investigación y simulación**: no envía órdenes a ningún exchange ni broker.

## Contenido

1. [Principios](#principios)
2. [Estado](#estado)
3. [Cómo usar el plugin](#cómo-usar-el-plugin)
4. [Referencia de comandos](#referencia-de-comandos)
5. [Skills y agentes](#skills-y-agentes)
6. [Cuando no existe volumen real](#cuando-no-existe-volumen-real)
7. [Estructura del plugin](#estructura-del-plugin)
8. [Workspace](#workspace-un-repositorio-aparte-tuyo)
9. [Experimentos](#experimentos)
10. [Instalación manual](#instalación-manual)
11. [Gestión de riesgo personal](#gestión-de-riesgo-personal)
12. [Código de referencia](#código-de-referencia-machine-learning-for-trading)
13. [Pruebas](#pruebas)
14. [Agregar una fuente o un mercado](#agregar-una-fuente-o-un-mercado)
15. [Límites conocidos](#límites-conocidos)

## Principios

1. **Descubrir, no cazar.** La unidad de investigación es un setup de trading versionado, no una estrategia cuyos parámetros se ajustan hasta que el backtest se ve bien. Los modelos se entrenan dentro de invariantes fijas, se evalúan con walk-forward y se cuentan.
2. **Datos antes que estrategias.** Un experimento declara lo que necesita (`requires: [trades, volume]`). El motor comprueba que la fuente lo entrega antes de cargar nada.
3. **El volumen es obligatorio.** Sin tamaño operado real, no hay experimento. Contar actualizaciones no es volumen. La única alternativa, cuando ninguna fuente tiene volumen real y el usuario la acepta, es el volumen de ticks (`requires: [trades, volume_ticks]`): no reemplaza al volumen y puede distorsionar los resultados, por lo que cada corrida lo advierte. Ver [Cuando no existe volumen real](#cuando-no-existe-volumen-real).
4. **Errores explícitos.** Un mercado o una fuente que no está implementada se niega a correr. Nunca devuelve números inventados.
5. **Costos siempre activos.** Comisiones, slippage y un barrido de costos son parte del experimento, no opciones.
6. **Holdout sellado y contabilidad de búsqueda.** El holdout se evalúa una sola vez, cuando el pipeline está congelado. Cada trial se registra y cuenta para el Deflated Sharpe.
7. **Código de referencia primero.** Antes de proponer una solución, Claude busca la implementación del libro y construye sobre ella.

## Estado

| Componente | Estado |
|---|---|
| Catálogo (fuentes, mercados, activos, timeframes, mapa de estrategias) | implementado |
| Binance USD-M aggTrades (descarga, checksum, normalización) | implementado, probado con datos sintéticos |
| CSV propio (`generic_csv`) | implementado, probado con datos sintéticos |
| Validación de volumen, tiempo, límites del día, lado, duplicados y huecos | implementado |
| Volumen de ticks como alternativa explícita (`volume_ticks`) | implementado |
| Validación de experimentos (`check-experiment`): setup, folds, holdout, menús de modelos, preregistro | implementado |
| Grabador de bookTicker en vivo (`record`) | implementado, no probado contra la red |
| Mercado de perpetuos cripto (reglas de comisiones) | implementado; funding no modelado |
| Código de referencia del libro (`ml4t-ref`, `ml4t-code-scout`) | implementado |
| Perfil de riesgo personal (`risk_profile.yaml`, `check-risk`) | implementado; lo aplica la simulación de la fase 2 |
| Runner fase 1: barras de tiempo, features con chequeo de look-ahead, labels, modelos walk-forward, rank IC con HAC (`run`) | implementado, probado con datos sintéticos |
| Registro de corridas (`run_log/`: SQLite + predicciones, direccionado por contenido) | implementado |
| Runner fase 2: simulación de estrategia, costos, barrido de costos, Deflated Sharpe | **pendiente** |
| Barras de ticks, de volumen y de dólares; ejecución `next_quote` | **pendiente** |
| `compare` | **pendiente** |
| bookTicker histórico de Binance | **no verificado**: usar `record` |
| Acciones, futuros, spot cripto, Polygon, OANDA | esqueletos que fallan con un mensaje claro |

> El adaptador de Binance todavía no se ha probado contra data.binance.vision. La primera prueba real debería ser un `fetch` de un solo día.

## Cómo usar el plugin

El plugin se usa desde Claude Code con comandos `/trading:*`. Cada comando también tiene su equivalente en la CLI `trading-engine`. El flujo completo, de cero a una corrida de investigación, es este:

### 1. Cargar el plugin y preparar el entorno

```bash
claude --plugin-dir /ruta/a/trading-plugin
```

Dentro de Claude Code, ejecuta `/trading:setup`. Comprueba si el motor responde y, si no, crea un entorno virtual en `engine/.venv` con las versiones fijadas de `requirements.txt` (necesita Python 3.12 o superior). Luego verifica que `trading-engine sources` lista las fuentes sin errores y ofrece sincronizar el código de referencia del libro. Si prefieres hacerlo a mano, ver [Instalación manual](#instalación-manual).

### 2. Crear el workspace

Los datos y los experimentos no viven en el plugin. Crea un repositorio aparte (fuera de OneDrive, Dropbox o iCloud) y apunta `TRADING_LAB_HOME` hacia él:

```bash
mkdir trading-lab && cd trading-lab
export TRADING_LAB_HOME="$PWD"
cp /ruta/a/trading-plugin/templates/workspace/CLAUDE.md .
cp /ruta/a/trading-plugin/templates/workspace/risk_profile.yaml .
```

Si no defines `TRADING_LAB_HOME`, el workspace es el directorio actual. Abre Claude Code dentro del workspace.

### 3. Revisar tu perfil de riesgo

`/trading:risk-profile` muestra y valida `risk_profile.yaml`. Mientras falten datos del broker (apalancamiento, margin call, stop-out, símbolos de la cuenta), `check-risk` avisa y no se simula ningún trade. Esos datos se leen del terminal MT5; nunca se completan de memoria.

### 4. Ver qué hay disponible

```
/trading:sources      fuentes de datos, su estado y sus capacidades
/trading:markets      perfiles de mercado y su estado de implementación
```

Una fuente o un mercado `not_implemented` se niega a correr. En la columna `volume` de las fuentes se ve la unidad de volumen de cada una.

### 5. Declarar un activo

```
/trading:add-asset BTCUSDT crypto_perp_usdt binance_um_futures
```

Registra el activo en el `catalog/assets.yaml` **del workspace** (el plugin no trae ninguno). Declara en `streams` solo lo que la fuente entrega; por ejemplo, nunca `quotes` si la fuente tiene `quotes: false`.

### 6. Descargar y validar datos

Empieza por un solo día:

```
/trading:fetch BTCUSDT 2024-01-01 2024-01-01
/trading:check-data BTCUSDT
```

Las dos fechas son inclusivas. Cada día se valida (volumen, tamaños y precios positivos, tiempo, límites del día UTC, lado agresor, duplicados y huecos de `trade_id`) y se escribe en Parquet solo si pasa. `check-data` resume cobertura, días faltantes y advertencias. Cuando todo se ve bien, descarga el rango completo.

Para usar tus propios archivos, deja CSV en `data/raw/generic_csv/{SYMBOL}/{stream}/{YYYY-MM-DD}.csv` (formato en el skill `add-source`).

### 7. Grabar cotizaciones en vivo (opcional)

El historial de bookTicker de Binance no está verificado, así que las cotizaciones L1 se graban en vivo. `/trading:record BTCUSDT,ETHUSDT` te da el comando para correr en **una terminal propia** que quede abierta (o en `tmux`, `nohup` o como servicio). Claude no lo inicia desde la sesión: un proceso en segundo plano muere al cerrar la sesión, y cada día sin grabar se pierde para siempre.

### 8. Crear un experimento

```
/trading:new-experiment mi_estrategia BTCUSDT,ETHUSDT 1h
```

Crea `experiments/mi_estrategia/` desde las plantillas y te guía sección por sección: mapa de estrategia, universo, cadencia, mapeo, costos, labels, familias de features, evaluación, menús de modelos y `research.md`. Claude pregunta, no inventa. Antes de proponer labels, features o folds busca la implementación de referencia del libro, y tú escribes (o confirmas) la hipótesis, el mecanismo económico, el preregistro y los criterios de éxito y de abandono. El experimento existe solo cuando `check-experiment` pasa.

### 9. Validar antes de correr

```
/trading:check-experiment experiments/mi_estrategia
/trading:trials experiments/mi_estrategia
```

`check-experiment` rechaza cualquier `CHANGE_ME`, comprueba que cada símbolo resuelve en su mercado y que la fuente cumple los requisitos, e imprime el plan de folds y el número de trials. `trials` explica cuántos trials y fits implica el experimento y qué efecto tiene sobre el Deflated Sharpe: cada config con nombre es un trial, incluidos los fallidos y los descartados.

### 10. Correr y leer los resultados

```
/trading:run experiments/mi_estrategia
/trading:run experiments/mi_estrategia --label fwd_ret_1h --config ridge_a1
```

El comando valida de nuevo, revisa que los datos cubran hasta el inicio del holdout, repasa contigo los chequeos previos de `research.md` y entrena los menús de modelos con walk-forward. Reporta diagnósticos de modelo y de señal (rank IC con inferencia HAC). Las corridas idénticas se reutilizan desde `run_log/`; `--rerun` las entrena de nuevo. Lo interpreta el agente `results-analyst`: primero manda la línea base lineal, y si su intervalo HAC incluye el cero, subir por la escalera de modelos no está justificado todavía.

La fase 1 no simula la estrategia: no hay Sharpe, drawdown ni costos todavía. Si la corrida se detiene con `LookAheadError`, una feature lee el futuro y hay que hacerla causal; el chequeo nunca se salta.

### 11. Revisar sesgos y mantener el holdout sellado

Antes de aceptar una conclusión, y después de cualquier cambio de setup, pide una revisión al agente `bias-reviewer` (look-ahead, fuga de datos, sobreajuste, datos sucios, costos mal aplicados). El holdout se evalúa **una sola vez**, con el pipeline congelado y solo cuando tú lo pidas: mirarlo antes lo gasta.

### Atajos útiles

- `/trading:ml4t <problema>`: busca en el código del libro la implementación de referencia y propone una solución adaptada al plugin.
- Cambiar un parámetro (umbral, top-k, lookback, nivel de costos) mantiene `setup_version`. Cambiar una mecánica (universo, cadencia, retraso de ejecución, estado de posiciones, lógica de entrada, nuevo componente de costos, nueva regla de stop) sube la versión y exige una línea base nueva. Registra cada cambio en el log de decisiones de `research.md`.

## Referencia de comandos

| Comando | Qué hace |
|---|---|
| `/trading:setup` | Crea el entorno Python del motor y comprueba que responde |
| `/trading:sources` | Lista fuentes de datos, estado y capacidades |
| `/trading:markets` | Lista perfiles de mercado y su estado |
| `/trading:add-asset <SYMBOL> <market_id> <source_id>` | Registra un activo en el catálogo del workspace |
| `/trading:fetch <SYMBOL> <inicio> <fin> [trades\|quotes]` | Descarga, valida y guarda datos de un rango |
| `/trading:check-data <SYMBOL> [trades\|quotes]` | Resume cobertura, días faltantes y advertencias |
| `/trading:record <símbolos>` | Explica cómo iniciar el grabador de bookTicker en vivo |
| `/trading:new-experiment <strategy_id> [SÍMBOLOS] [cadencia]` | Crea un experimento desde las plantillas |
| `/trading:check-experiment <carpeta>` | Valida un experimento y muestra el plan de folds |
| `/trading:trials <carpeta>` | Contabilidad de búsqueda: trials, fits y Deflated Sharpe |
| `/trading:run <carpeta> [--label N] [--config N] [--rerun]` | Entrena los menús walk-forward y reporta diagnósticos |
| `/trading:risk-profile [ruta]` | Muestra y valida el perfil de riesgo personal |
| `/trading:ml4t <problema>` | Resuelve un problema partiendo del código de referencia del libro |
| `/trading:compare [ids]` | Comparar corridas o experimentos (**pendiente**) |

Los mismos pasos están disponibles en la terminal como `trading-engine <subcomando>`: `sources`, `markets`, `assets`, `fetch`, `check-data`, `check-experiment`, `run`, `check-risk`, `record`.

## Skills y agentes

Los skills son conocimiento que Claude carga cuando hace falta:

| Skill | Para qué sirve |
|---|---|
| `quantitative-trading` | Base de conocimiento del libro (capítulos, patrones, glosario) |
| `experiment-design` | Cómo se arma y se valida un experimento |
| `data-schema` | Esquema normalizado de trades y quotes, unidades de volumen, reglas de validación |
| `add-source` | Cómo agregar un adaptador de datos |
| `market-profiles` | Perfiles de mercado y reglas de ejecución que cada uno necesita |
| `execution-model` | Cómo se simulan las órdenes: precio de relleno, comisiones, slippage, stops |
| `trading-metrics` | Métricas de modelo, señal y estrategia; correcciones por pruebas múltiples |
| `risk-management` | Tu gestión de riesgo personal y la cuenta simulada |

Los agentes:

| Agente | Para qué sirve |
|---|---|
| `results-analyst` | Interpreta resultados por capas (modelo, señal, estrategia), costos, muestra y búsqueda |
| `bias-reviewer` | Busca look-ahead, fuga, sobreajuste, datos sucios, costos mal aplicados y uso prematuro del holdout |
| `ml4t-code-scout` | Busca en el código del libro la implementación de referencia, con archivos, líneas y permalinks |

## Cuando no existe volumen real

El volumen real es lo que muestra la convicción detrás de un movimiento de precio. Por eso es obligatorio: sin él no hay experimento. Si ninguna fuente accesible entrega tamaño operado real, existe una única alternativa, y solo si **tú la autorizas**: el volumen de ticks.

**El volumen de ticks no es volumen real ni lo reemplaza.** Cuenta operaciones, no la cantidad operada, y puede distorsionar los resultados finales.

Cómo se usa:

1. Busca volumen real en todas las fuentes del catálogo y en las alternativas a las que tengas acceso (`/trading:sources`). Que una fuente no lo tenga no basta.
2. Declara la fuente con `volume_unit: ticks` en el `catalog/sources.yaml` del workspace y anota que se buscó volumen real y no se encontró.
3. En el `setup.yaml` del experimento, pide `volume_ticks` en `universe.requires` en lugar de `volume`. Pedir ambos a la vez es un error, así que un experimento nunca mezcla volumen real con ticks.
4. `check-experiment`, `run` y `check-data` imprimen una advertencia de que el volumen es un conteo de ticks.

Qué cambia en los datos:

- En las barras, `volume`, `buy_volume` y `sell_volume` cuentan ticks. `quote_volume` y `vwap` quedan nulos, nunca inventados. Una feature que los necesite produce nulos y esas filas se descartan (`run` informa cuántas), así que conviene diseñar features a partir del precio y de los conteos de ticks.
- En un CSV propio con `volume_unit: ticks`, la columna `size` es opcional y vale 1 por fila.
- Todo resultado que dependa de ticks debe decirlo explícitamente. Cuando haya una fuente con volumen real, reemplázala y repite el experimento.

## Estructura del plugin

```
trading-plugin/
├── .claude-plugin/plugin.json   manifiesto (nombre "trading" -> comandos /trading:*)
├── commands/                    un archivo de instrucciones por comando
├── skills/                      conocimiento que Claude carga bajo demanda (quantitative-trading = el libro)
├── agents/                      results-analyst, bias-reviewer, ml4t-code-scout
├── hooks/                       bloquea llamadas a endpoints de órdenes
├── bin/trading-engine           lanzador del motor (Claude Code pone bin/ en el PATH)
├── bin/ml4t-ref                 copia local del código del libro (sync, status, path, url)
├── catalog/                     definiciones de referencia (YAML)
├── templates/                   plantillas experiment/ y workspace/ (CLAUDE.md, risk_profile.yaml)
├── requirements.txt             entorno de investigación fijado (Python 3.12+)
└── engine/                      paquete Python (se ejecuta con bin/trading-engine)
    ├── trading_engine/core/     interfaces, esquema, errores, rutas, tiempo
    ├── trading_engine/sources/  adaptadores de datos
    ├── trading_engine/markets/  reglas de mercado
    ├── trading_engine/data/     ingesta, validación, almacenamiento, grabador
    ├── trading_engine/experiment.py  carga y validación de experimentos
    ├── trading_engine/runner.py      runner de investigación (barras, features, labels, folds, diagnósticos)
    └── tests/
```

## Workspace (un repositorio aparte, tuyo)

Los datos y los experimentos no viven en el plugin. Crea un repositorio de workspace:

```
trading-lab/
├── CLAUDE.md                    copia de templates/workspace/CLAUDE.md
├── risk_profile.yaml            tus reglas de riesgo personales (copia de templates/workspace/risk_profile.yaml)
├── catalog/*.yaml               opcional: agrega o sobrescribe entradas del plugin por id
├── data/
│   ├── raw/{fuente}/{símbolo}/{stream}/...            descargas y grabaciones originales
│   ├── raw/binance_um_futures/recorder_events.jsonl   conexiones/desconexiones del grabador
│   └── {fuente}/{mercado}/{símbolo}/{stream}/{YYYY-MM-DD}.parquet
└── experiments/<strategy_id>/
    ├── setup.yaml               setup de trading versionado (invariantes)
    ├── training/<label>.yaml    menú de modelos por label; cada entrada es un trial
    ├── features.py              una función por familia de features
    ├── research.md              mapa de estrategia, preregistro, log de decisiones
    └── run_log/                 cada corrida, incluidas las fallidas (registry.db + predictions/)
```

Define `TRADING_LAB_HOME` con la ruta de ese repositorio. Si no, el workspace es el directorio actual.

Mantén el workspace **fuera de OneDrive, Dropbox o iCloud**: los datos ocupan gigabytes y el grabador escribe sin parar, lo que satura la sincronización y puede bloquear archivos.

Cada archivo de catálogo del workspace (`sources`, `markets`, `assets`, `timeframes`, `strategy_map`) se combina con el del plugin por id: lo que declares agrega o sobrescribe entradas sin quitar el resto.

## Experimentos

Un experimento replica un caso de estudio del repositorio del libro (`case_studies/<id>/config/setup.yaml`, `config/training/<label>.yaml`, `run_log/`). Ver el skill `experiment-design`. En resumen:

- `setup.yaml` fija las invariantes: mapa de estrategia (familia, fuente de edge, modos de falla), universo, cadencia de decisión y retraso de ejecución, mapeo de score a trade, costos con barrido de costos, labels, registro de features, métrica de selección y protocolo de evaluación.
- Cambiar un parámetro mantiene la versión del setup; cambiar una mecánica la sube y exige una línea base nueva.
- Los folds walk-forward retroceden desde el holdout sellado, con un purge igual al horizonte del label. Todos los períodos son `[inicio, fin)`; las fechas de `fetch` son inclusivas.
- Cada label tiene un menú de modelos con una línea base lineal obligatoria. `check-experiment` imprime el plan de folds y el número de trials que se usa para el Deflated Sharpe.
- `research.md` contiene la hipótesis, el mecanismo económico, el preregistro y los criterios de éxito y de abandono; el motor rechaza el experimento mientras estén vacíos.

`/trading:new-experiment <strategy_id>` crea uno desde `templates/experiment/` y te guía. `trading-engine run <carpeta>` entrena los menús de modelos con walk-forward y reporta diagnósticos de modelo y de señal (rank IC con inferencia HAC de `ml4t-diagnostic`); el holdout sellado nunca se lee.

## Instalación manual

Requiere Python 3.12 o superior. Dentro de Claude Code, `/trading:setup` prepara el entorno. A mano:

```bash
# 1. Entorno del motor con versiones fijadas (bin/trading-engine lo detecta solo)
python -m venv trading-plugin/engine/.venv
trading-plugin/engine/.venv/Scripts/python -m pip install -r trading-plugin/requirements.txt   # Windows
# trading-plugin/engine/.venv/bin/python -m pip install -r trading-plugin/requirements.txt     # macOS/Linux
# Alternativa: tu propio intérprete en TRADING_PYTHON=/ruta/a/python

# 2. Comprobar
trading-plugin/bin/trading-engine sources
trading-plugin/bin/trading-engine markets
trading-plugin/bin/trading-engine assets

# 3. Primera prueba: declara un activo en el workspace (/trading:add-asset) y descarga un día
export TRADING_LAB_HOME=/ruta/a/trading-lab
trading-plugin/bin/trading-engine fetch <SYMBOL> --start <YYYY-MM-DD> --end <YYYY-MM-DD>
trading-plugin/bin/trading-engine check-data <SYMBOL>

# 4. Grabar cotizaciones en vivo, en una terminal propia (no se pueden recuperar después)
trading-plugin/bin/trading-engine record --symbols <símbolo>,<símbolo>
```

En Windows, `bin/trading-engine` se ejecuta desde Git Bash, que también es el shell de la herramienta Bash de Claude Code. Dentro de Claude Code, `bin/` está en el PATH y basta con `trading-engine`.

Para cargar Claude Code con el plugin en desarrollo, usa `claude --plugin-dir /ruta/a/trading-plugin`.

## Gestión de riesgo personal

La tolerancia al riesgo es personal, así que las reglas viven en el `risk_profile.yaml` del workspace (plantilla en `templates/workspace/`), están descritas en el skill `risk-management` y se validan con `trading-engine check-risk` o `/trading:risk-profile`:

- Sizing fraccional fijo: como máximo 1% del capital en riesgo por trade, 3% entre todos los trades abiertos, y una posición de como máximo 25% del capital.
- Filtro de estado con RSI: sin compras con RSI > 70, sin ventas con RSI < 30.
- Kill switch: pausa de 2 horas tras 3 trades perdedores consecutivos en todo el portafolio, más una escalera de drawdown gradual (5/10/15/20/30%).
- Stop-loss, take-profit, trailing stop, break-even y cierres parciales configurables, calibrados antes de evaluar.
- Relación beneficio/riesgo entre 1,5 y 3; toda distancia en múltiplos de ATR, nunca en unidades de precio.
- Cuenta simulada: Exness Standard Cent, 10.000 USC (100 USD), MT5. Las condiciones del broker se confirman desde el terminal.
- Las señales se investigan con volumen real, que es lo que muestra la convicción de un movimiento. El volumen de ticks solo se usa si ninguna fuente puede entregar volumen real y tú lo autorizas.

Donde una regla personal y el libro difieren, gana el libro; el skill registra cada decisión y su fuente.

## Código de referencia: Machine Learning for Trading

El skill `quantitative-trading` resume el libro. Antes de proponer una solución, Claude busca la implementación de referencia en el [repositorio del libro](https://github.com/stefan-jansen/machine-learning-for-trading) y construye sobre ella:

- `ml4t-ref sync [ref]` mantiene una copia local de solo lectura (clon parcial: el `.py` de cada notebook, los README y las configuraciones; ~40 MB). La ruta por defecto es `~/.cache/ml4t/machine-learning-for-trading`, configurable con `ML4T_REPO_DIR`. `ref` fija un commit cuando necesitas reproducibilidad.
- El agente `ml4t-code-scout` busca en esa copia y devuelve archivos, líneas, dependencias y permalinks.
- `/trading:ml4t <problema>` lo encadena todo: encuentra el código y propone la solución adaptada al plugin.
- La regla vive en `templates/workspace/CLAUDE.md`, así que siempre aplica en el workspace, no solo cuando se activa el skill.

## Pruebas

```bash
python -m pip install -r requirements.txt
cd engine && python -m pytest -q
```

## Agregar una fuente o un mercado

Lee `skills/add-source` y `skills/market-profiles`. Regla: una fuente o un mercado pasa a `implemented` solo después de validar un día real, con pruebas de sus reglas.

## Límites conocidos

- `hooks/block_orders.sh` es una protección contra accidentes, no una barrera de seguridad: cualquiera con acceso al shell puede esquivarlo. La protección real es no tener credenciales de trading en el entorno.
- `bars_per_year` y las duraciones del walk-forward asumen un calendario 24/7. Los mercados con sesiones necesitan calendarios de trading.
- Con solo trades (sin quotes) el spread no es observable. Los resultados con esa aproximación deben indicarlo.
- El funding de los perpetuos no está modelado: `check-experiment` lo advierte, y los resultados deben decir que lo excluyen.
- Las barras de ticks, de volumen y de dólares, y la ejecución `next_quote`, aún no existen: solo hay barras de tiempo.
- La fase 1 del runner no simula la estrategia: no hay Sharpe, drawdown ni costos todavía.
