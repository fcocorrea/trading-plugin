# trading — framework de investigación cuantitativa

Un laboratorio de investigación multimercado para **Claude Code y OpenCode**, construido sobre el flujo de trabajo de *Machine Learning for Trading* (Stefan Jansen, 3.ª edición). Sirve para diseñar, validar y registrar investigación sobre datos históricos. **Solo investigación y simulación**: no envía órdenes a ningún exchange ni broker.

## Contenido

1. [Principios](#principios)
2. [Estado](#estado)
3. [Dos arneses, un contenido](#dos-arneses-un-contenido)
4. [Cómo usar el framework](#cómo-usar-el-framework)
5. [Referencia de comandos](#referencia-de-comandos)
6. [Skills y agentes](#skills-y-agentes)
7. [Cuando no existe volumen real](#cuando-no-existe-volumen-real)
8. [Estructura del framework](#estructura-del-framework)
9. [Workspace](#workspace-un-repositorio-aparte-tuyo)
10. [Experimentos](#experimentos)
11. [Instalación manual](#instalación-manual)
12. [Gestión de riesgo personal](#gestión-de-riesgo-personal)
13. [Código de referencia](#código-de-referencia-machine-learning-for-trading)
14. [Pruebas](#pruebas)
15. [Agregar una fuente o un mercado](#agregar-una-fuente-o-un-mercado)
16. [Límites conocidos](#límites-conocidos)

## Principios

1. **Descubrir, no cazar.** La unidad de investigación es un setup de trading versionado, no una estrategia cuyos parámetros se ajustan hasta que el backtest se ve bien. Los modelos se entrenan dentro de invariantes fijas, se evalúan con walk-forward y se cuentan.
2. **Datos antes que estrategias.** Un experimento declara lo que necesita (`requires: [trades, volume]`). El motor comprueba que la fuente lo entrega antes de cargar nada.
3. **El volumen es obligatorio.** Sin tamaño operado real, no hay experimento. Contar actualizaciones no es volumen. La única alternativa, cuando ninguna fuente tiene volumen real y el usuario la acepta, es el volumen de ticks (`requires: [trades, volume_ticks]`): no reemplaza al volumen y puede distorsionar los resultados, por lo que cada corrida lo advierte. Ver [Cuando no existe volumen real](#cuando-no-existe-volumen-real).
4. **Errores explícitos.** Un mercado o una fuente que no está implementada se niega a correr. Nunca devuelve números inventados.
5. **Costos siempre activos.** Comisiones, slippage y un barrido de costos son parte del experimento, no opciones.
6. **Holdout sellado y contabilidad de búsqueda.** El holdout se evalúa una sola vez, cuando el pipeline está congelado. Cada trial se registra y cuenta para el Deflated Sharpe.
7. **Código de referencia primero.** Antes de proponer una solución, el agente busca la implementación del libro y construye sobre ella.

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
| Perfil de riesgo personal (`risk_profile.yaml`, `check-risk`) | implementado; `backtest` aplica el tamaño, el stop (estructural más un buffer en ATR, o un múltiplo de ATR), el take-profit a un múltiplo del riesgo real y el break-even, la pausa por racha y la escalera de drawdown (trailing y cierres parciales aún no) |
| Runner fase 1: barras de tiempo, features con chequeo de look-ahead, labels, modelos walk-forward, rank IC con HAC (`run`) | implementado, probado con datos sintéticos |
| Registro de corridas (`run_log/`: SQLite + predicciones, direccionado por contenido) | implementado |
| Backtest de estrategias basadas en reglas (`backtest`): simulación por barras con costos, perfil de riesgo, barrido de costos, líneas base y Deflated Sharpe acumulado entre experimentos | implementado, probado con datos sintéticos; un símbolo por experimento; sin trailing ni cierres parciales; break-even simulado cubriendo costos; funding no modelado |
| Runner fase 2: simulación de las predicciones de los modelos de `run` | **pendiente** |
| Barras de ticks, de volumen y de dólares; ejecución `next_quote` | **pendiente** |
| `compare` | **pendiente** |
| bookTicker histórico de Binance | **no verificado**: usar `record` |
| Acciones, futuros, spot cripto, Polygon, OANDA | esqueletos que fallan con un mensaje claro |

> El adaptador de Binance todavía no se ha probado contra data.binance.vision. La primera prueba real debería ser un `fetch` de un solo día.

## Dos arneses, un contenido

El framework es el mismo para los dos arneses: mismos skills, mismos agentes, mismos comandos, mismas reglas. Lo único que cambia es cómo cada uno descubre esos archivos.

La fuente única es `content/`:

```
content/
├── skills/<id>/...        una carpeta por skill
├── agents/<nombre>.md     results-analyst, bias-reviewer, ml4t-code-scout
├── commands/<nombre>.md   un archivo por comando
└── workspace/instructions.md   plantilla del workspace (se copia como CLAUDE.md o AGENTS.md)
```

`scripts/render.py` genera desde ahí los dos layouts:

| | Claude Code | OpenCode |
|---|---|---|
| Skills | `skills/<id>/SKILL.md` | `.opencode/skills/<id>/SKILL.md` |
| Agentes | `agents/<nombre>.md` | `.opencode/agents/<nombre>.md` |
| Comandos | `commands/<nombre>.md` (`/trading:<nombre>`) | `.opencode/commands/trading/<nombre>.md` (`/trading/<nombre>`) |
| Instrucciones del workspace | `templates/workspace/CLAUDE.md` | `templates/workspace/AGENTS.md` |
| Bloqueo de órdenes | `hooks/` + `.claude-framework/framework.json` | `.opencode/frameworks/trading/` |

**Nunca edites los archivos generados**: se sobrescriben. Edita `content/` y renderiza:

```bash
python scripts/render.py           # escribe los dos layouts
python scripts/render.py --check   # falla si alguno no coincide con content/
```

El template usa variables y bloques por arnés, así que la diferencia entre ambos queda explícita en el propio texto: `{{framework_root}}`, `{{command_prefix}}`, y bloques `{{#claude}}` / `{{#opencode}}` para lo que solo aplica a uno (por ejemplo, `allowed-tools` de Claude o los `permissions` de OpenCode). El resto del contenido es literalmente el mismo archivo.

## Cómo usar el framework

Los comandos se invocan como `/trading:<nombre>` en Claude Code y `/trading/<nombre>` en OpenCode. Cada comando también tiene su equivalente en la CLI `trading-engine`, que es idéntica en ambos arneses. El flujo completo, de cero a una corrida de investigación, es este:

### 1. Instalar el framework y preparar el entorno

**OpenCode.** Los comandos, los agentes, los skills y el framework viven en `.opencode/` de este repositorio, así que ya funcionan al abrir OpenCode aquí. Para tenerlos en **cualquier** workspace, instálalos en la configuración global:

```powershell
./scripts/install.ps1          # Windows -> $HOME\.config\opencode
./scripts/install.sh           # macOS/Linux -> ${XDG_CONFIG_HOME:-$HOME/.config}/opencode
```

Los scripts copian comandos, agentes, skills y el framework, y escriben la ruta del repositorio en `frameworks/trading/root.txt` para que el framework encuentre `bin/`, `engine/` y `templates/` desde fuera. Vuelve a ejecutarlos cuando cambies algo del framework.

**Claude Code.** Carga el repositorio como framework, desde el marketplace o directamente:

```bash
claude --framework-dir /ruta/a/trading-research-framework
```

En ambos casos, ejecuta después `/trading:<setup>` (Claude Code) o `/trading/setup` (OpenCode). Comprueba si el motor responde y, si no, crea un entorno virtual en `engine/.venv` con las versiones fijadas de `requirements.txt` (necesita Python 3.12 o superior). Luego verifica que `trading-engine sources` lista las fuentes sin errores y ofrece sincronizar el código de referencia del libro. Si prefieres hacerlo a mano, ver [Instalación manual](#instalación-manual).

### 2. Crear el workspace

Los datos y los experimentos no viven en el framework. Crea un repositorio aparte (fuera de OneDrive, Dropbox o iCloud) y apunta `TRADING_LAB_HOME` hacia él:

```bash
mkdir trading-lab && cd trading-lab
export TRADING_LAB_HOME="$PWD"
cp /ruta/a/trading-research-framework/templates/workspace/AGENTS.md .    # OpenCode
cp /ruta/a/trading-research-framework/templates/workspace/CLAUDE.md .    # Claude Code
cp /ruta/a/trading-research-framework/templates/workspace/risk_profile.yaml .
```

Si no defines `TRADING_LAB_HOME`, el workspace es el directorio actual. Abre el arnés que uses dentro del workspace.

### 3. Revisar tu perfil de riesgo

`/trading:<risk-profile>` / `/trading/risk-profile` muestra y valida `risk_profile.yaml`. Mientras falten datos del broker (apalancamiento, margin call, stop-out, símbolos de la cuenta), `check-risk` avisa. El agente te pregunta cómo quieres completarlos: la especificación de contratos de tu plataforma o broker, valores que tú indiques, o supuestos que declares de forma explícita. El framework no depende de ninguna plataforma en particular. Nunca se completan de memoria, y todo resultado que dependa de supuestos lo indica.

### 4. Ver qué hay disponible

```
trading-engine sources     fuentes de datos, su estado y sus capacidades
trading-engine markets     perfiles de mercado y su estado de implementación
```

Una fuente o un mercado `not_implemented` se niega a correr. En la columna `volume` de las fuentes se ve la unidad de volumen de cada una.

### 5. Declarar un activo

```
trading-engine markets    # confirma que el mercado está implementado
```

El alta se hace con el comando del arnés, `add-asset <SYMBOL> <market_id> <source_id>`, o editando el `catalog/assets.yaml` del workspace. Registra el activo en el catálogo **del workspace** (el framework no trae ninguno). Declara en `streams` solo lo que la fuente entrega; por ejemplo, nunca `quotes` si la fuente tiene `quotes: false`.

### 6. Descargar y validar datos

Empieza por un solo día:

```
trading-engine fetch <SYMBOL> --start 2024-01-01 --end 2024-01-01
trading-engine check-data <SYMBOL>
```

Las dos fechas son inclusivas. Cada día se valida (volumen, tamaños y precios positivos, tiempo, límites del día UTC, lado agresor, duplicados y huecos de `trade_id`) y se escribe en Parquet solo si pasa. `check-data` resume cobertura, días faltantes y advertencias. Cuando todo se ve bien, descarga el rango completo.

Para usar tus propios archivos, deja CSV en `data/raw/generic_csv/{SYMBOL}/{stream}/{YYYY-MM-DD}.csv` (formato en el skill `add-source`).

### 7. Grabar cotizaciones en vivo (opcional)

El historial de bookTicker de Binance no está verificado, así que las cotizaciones L1 se graban en vivo. El comando `record <símbolos>` te da la orden para correr en **una terminal propia** que quede abierta (o en `tmux`, `nohup` o como servicio). El agente no la inicia desde la sesión: un proceso en segundo plano muere al cerrar la sesión, y cada día sin grabar se pierde para siempre.

### 8. Crear un experimento

```
/trading/new-experiment mi_estrategia BTCUSDT,ETHUSDT 1h   # OpenCode
/trading:new-experiment mi_estrategia BTCUSDT,ETHUSDT 1h   # Claude Code
```

Crea `experiments/mi_estrategia/` desde las plantillas y te guía sección por sección: mapa de estrategia, universo, cadencia, mapeo, costos, labels, familias de features, evaluación, menús de modelos y `research.md`. El agente pregunta, no inventa. Antes de proponer labels, features o folds busca la implementación de referencia del libro, y tú escribes (o confirmas) la hipótesis, el mecanismo económico, el preregistro y los criterios de éxito y de abandono. El experimento existe solo cuando `check-experiment` pasa.

### 9. Validar antes de correr

```
trading-engine check-experiment experiments/mi_estrategia
```

Y `trials <carpeta>` (o `check-experiment`) explica cuántos trials y fits implica el experimento y qué efecto tiene sobre el Deflated Sharpe: cada config con nombre es un trial, incluidos los fallidos y los descartados.

`check-experiment` rechaza cualquier `CHANGE_ME`, comprueba que cada símbolo resuelve en su mercado y que la fuente cumple los requisitos, e imprime el plan de folds y el número de trials.

### 10. Correr y leer los resultados

```
trading-engine run experiments/mi_estrategia
trading-engine run experiments/mi_estrategia --label fwd_ret_1h --config ridge_a1
```

El comando valida de nuevo, revisa que los datos cubran hasta el inicio del holdout, repasa contigo los chequeos previos de `research.md` y entrena los menús de modelos con walk-forward. Reporta diagnósticos de modelo y de señal (rank IC con inferencia HAC). Las corridas idénticas se reutilizan desde `run_log/`; `--rerun` las entrena de nuevo. Lo interpreta el agente `results-analyst`: primero manda la línea base lineal, y si su intervalo HAC incluye el cero, subir por la escalera de modelos no está justificado todavía.

`run` mide diagnósticos de modelo y de señal; no simula una estrategia, y para eso está `backtest` (paso siguiente). Si la corrida se detiene con `LookAheadError`, una feature lee el futuro y hay que hacerla causal; el chequeo nunca se salta.

### 11. Simular una estrategia de reglas

Si el experimento incluye un `strategy.py` con `signals(bars)` (la posición deseada tras cada cierre: +1, -1 o 0), `backtest` lo simula sobre las ventanas de validación:

```
trading-engine backtest experiments/mi_estrategia
```

Requisitos: `costs.slippage_bps` en `setup.yaml` (con `estimated_half_spread`, el medio spread estimado) y, en `risk_profile.yaml`, las especificaciones de contrato del símbolo en `account.symbols` (tamaño de contrato, lote mínimo, paso de lote, lote máximo). Si faltan, el agente te las pide; nunca las supone. El informe trae retorno neto por fold, trades, costos, barrido de costos y costo de equilibrio, la misma señal con timing aleatorio, mantener la misma exposición neta (corta si la estrategia fue neta corta), el Deflated Sharpe con los trials acumulados del workspace y cada criterio de rentabilidad. Solo se ejecutan órdenes en barras con operaciones dentro de la sesión del mercado: con el mercado cerrado (fines de semana y pausa diaria en `otc_cfd`) la orden espera a la primera barra que opera y se llena en su apertura, con el gap incluido. Los backtests idénticos se reutilizan; cualquier cambio en `strategy.py` es un trial nuevo.

### 12. Revisar sesgos y mantener el holdout sellado

Antes de aceptar una conclusión, y después de cualquier cambio de setup, pide una revisión al agente `bias-reviewer` (look-ahead, fuga de datos, sobreajuste, datos sucios, costos mal aplicados). El holdout se evalúa **una sola vez**, con el pipeline congelado y solo cuando tú lo pidas: mirarlo antes lo gasta.

### Descubrir estrategias automáticamente

Si no quieres diseñar tú el experimento, pídele a tu agente que descubra una estrategia (por ejemplo: «encuentra una estrategia rentable de day trading en BTCUSDT con volumen») o invoca el comando:

```
/trading/discover BTCUSDT "day trading" 1h 8    # OpenCode
/trading:discover BTCUSDT "day trading" 1h 8    # Claude Code
```

Todos los argumentos son opcionales: lo que falte lo elige o lo propone el agente y lo justifica. El comando carga el skill `strategy-discovery`, que sigue este flujo:

1. Toma el activo que indiques; si no indicas ninguno, elige uno entre los declarados en el workspace o propone uno de un mercado implementado. Si faltan datos, los descarga de una fuente gratuita implementada (hoy, Binance USD-M). Los archivos de otros proveedores gratuitos (Dukascopy, HistData, TrueFX, Tickstory, ForexSB, exportaciones de tu plataforma) los descargas tú y entran por `generic_csv`, siempre que el mercado esté implementado.
2. Lee las estrategias que ya evaluaste (`experiments/*/strategy.md`) para no repetirlas.
3. Plantea una estrategia con hipótesis económica, usando volumen para medir la confianza de los movimientos e indicadores técnicos (medias móviles, osciladores, VWAP, bandas, velas). La referencia es Murphy: `content/skills/strategy-discovery/references/murphy.md`.
4. Crea `experiments/<nombre_descriptivo>/` con `strategy.md` (descripción y, al final, conclusiones), `strategy.py` (las reglas), `test_strategy.py` y el experimento completo (`setup.yaml`, `training/`, `features.py`, `research.md`).
5. Valida (`check-experiment`, `check-risk`, pruebas de las reglas con `trading-engine test`), corre el backtest compartido (`backtest`) y revisa sesgos con `bias-reviewer`. Antes del backtest te pide las especificaciones de contrato del símbolo (tamaño de contrato, lote mínimo, paso de lote, lote máximo): nunca las supone.
6. Si la estrategia no es rentable, documenta por qué y plantea otra distinta. Se detiene en la primera rentable o al agotar el presupuesto (8 estrategias por corrida, ajustable).

«Rentable» significa, en las ventanas de validación y nunca en el holdout: retorno neto positivo tras costos, al menos 100 trades, positiva en al menos el 60% de los folds, supervivencia a costos 2x, Deflated Sharpe de al menos 0,95 con **todas** las estrategias probadas contadas como trials (también las de corridas anteriores sobre el mismo activo y período), drawdown dentro de tu escalera de riesgo y mejor que el 95% de los sorteos de la misma señal con timing aleatorio y las mismas salidas. Puede terminar con «no se encontró ninguna»; eso también se documenta. El holdout solo se evalúa una vez, y solo si tú lo pides.

Todas las estrategias se simulan con el mismo arnés del motor (`trading-engine backtest`), así que los resultados son comparables, y los trials se acumulan solos: cada backtest registrado en cualquier experimento del workspace sobre el mismo símbolo y un período que se solape cuenta para el Deflated Sharpe, incluidos los descartados.

### Atajos útiles

- El comando `ml4t <problema>` busca en el código del libro la implementación de referencia y propone una solución adaptada al framework.
- Cambiar un parámetro (umbral, top-k, lookback, nivel de costos) mantiene `setup_version`. Cambiar una mecánica (universo, cadencia, retraso de ejecución, estado de posiciones, lógica de entrada, nuevo componente de costos, nueva regla de stop) sube la versión y exige una línea base nueva. Registra cada cambio en el log de decisiones de `research.md`.

## Referencia de comandos

La misma lista en los dos arneses; solo cambia el separador.

| Claude Code | OpenCode | Qué hace |
|---|---|---|
| `/trading:setup` | `/trading/setup` | Crea el entorno Python del motor y comprueba que responde |
| `/trading:sources` | `/trading/sources` | Lista fuentes de datos, estado y capacidades |
| `/trading:markets` | `/trading/markets` | Lista perfiles de mercado y su estado |
| `/trading:add-asset <SYMBOL> <market_id> <source_id>` | `/trading/add-asset ...` | Registra un activo en el catálogo del workspace |
| `/trading:fetch <SYMBOL> <inicio> <fin> [trades\|quotes]` | `/trading/fetch ...` | Descarga, valida y guarda datos de un rango |
| `/trading:check-data <SYMBOL> [trades\|quotes]` | `/trading/check-data ...` | Resume cobertura, días faltantes y advertencias |
| `/trading:record <símbolos>` | `/trading/record ...` | Explica cómo iniciar el grabador de bookTicker en vivo |
| `/trading:discover [SÍMBOLO] [estilo] [cadencia] [presupuesto]` | `/trading/discover ...` | Descubre una estrategia con el skill `strategy-discovery`: propone, implementa, prueba y backtestea en bucle |
| `/trading:new-experiment <strategy_id> [SÍMBOLOS] [cadencia]` | `/trading/new-experiment ...` | Crea un experimento desde las plantillas |
| `/trading:check-experiment <carpeta>` | `/trading/check-experiment ...` | Valida un experimento y muestra el plan de folds |
| `/trading:trials <carpeta>` | `/trading/trials ...` | Contabilidad de búsqueda: trials, fits y Deflated Sharpe |
| `/trading:run <carpeta> [--label N] [--config N] [--rerun]` | `/trading/run ...` | Entrena los menús walk-forward y reporta diagnósticos |
| `/trading:backtest <carpeta> [--rerun] [--draws N]` | `/trading/backtest ...` | Backtest de `strategy.py` en las ventanas de validación, con costos, perfil de riesgo, líneas base y Deflated Sharpe |
| `/trading:risk-profile [ruta]` | `/trading/risk-profile ...` | Muestra y valida el perfil de riesgo personal |
| `/trading:ml4t <problema>` | `/trading/ml4t ...` | Resuelve un problema partiendo del código de referencia del libro |
| `/trading:compare [ids]` | `/trading/compare ...` | Comparar corridas o experimentos (**pendiente**) |

Los mismos pasos están disponibles en la terminal como `trading-engine <subcomando>`: `sources`, `markets`, `assets`, `root`, `fetch`, `check-data`, `check-experiment`, `run`, `backtest`, `test`, `check-risk`, `record`.

## Skills y agentes

Los skills son conocimiento que el arnés carga bajo demanda. Su fuente está en `content/skills/` y se renderiza a ambos layouts:

| Skill | Para qué sirve |
|---|---|
| `quantitative-trading` | Base de conocimiento del libro (capítulos, patrones, glosario) |
| `strategy-discovery` | Descubre estrategias rentables con volumen e indicadores técnicos: las propone, implementa, prueba con backtest y repite con presupuesto fijo |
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

1. Busca volumen real en todas las fuentes del catálogo y en las alternativas a las que tengas acceso (`trading-engine sources`). Que una fuente no lo tenga no basta.
2. Declara la fuente con `volume_unit: ticks` en el `catalog/sources.yaml` del workspace y anota que se buscó volumen real y no se encontró.
3. En el `setup.yaml` del experimento, pide `volume_ticks` en `universe.requires` en lugar de `volume`. Pedir ambos a la vez es un error, así que un experimento nunca mezcla volumen real con ticks.
4. `check-experiment`, `run` y `check-data` imprimen una advertencia de que el volumen es un conteo de ticks.

Qué cambia en los datos:

- En las barras, `volume`, `buy_volume` y `sell_volume` cuentan ticks. `quote_volume` y `vwap` quedan nulos, nunca inventados. Una feature que los necesite produce nulos y esas filas se descartan (`run` informa cuántas), así que conviene diseñar features a partir del precio y de los conteos de ticks.
- En un CSV propio con `volume_unit: ticks`, la columna `size` es opcional y vale 1 por fila.
- Todo resultado que dependa de ticks debe decirlo explícitamente. Cuando haya una fuente con volumen real, reemplázala y repite el experimento.

## Estructura del framework

```
trading-research-framework/
├── AGENTS.md                    instrucciones para trabajar en el framework (OpenCode)
├── CLAUDE.md                    apunta a AGENTS.md (Claude Code)
├── content/                     fuente única de skills, agentes, comandos e instrucciones del workspace
│   ├── skills/<id>/...          se renderiza a skills/ y .opencode/skills/
│   ├── agents/                  se renderiza a agents/ y .opencode/agents/
│   ├── commands/                se renderiza a commands/ y .opencode/commands/trading/
│   └── workspace/instructions.md   se renderiza a templates/workspace/{CLAUDE,AGENTS}.md
├── scripts/render.py            genera los dos layouts desde content/ (--check detecta diferencias)
├── scripts/install.ps1|.sh      copia el layout de OpenCode a la configuración global
├── skills/, agents/, commands/  generados: layout de Claude Code
├── .opencode/                   generado + framework de OpenCode
│   ├── commands/trading/        un archivo por comando (/trading/<nombre>)
│   ├── agents/                  results-analyst, bias-reviewer, ml4t-code-scout
│   ├── skills/                  conocimiento que OpenCode carga bajo demanda
│   └── frameworks/trading/         PATH con bin/, TRADING_framework_ROOT y bloqueo de endpoints de órdenes
├── .claude-framework/framework.json   manifiesto del framework de Claude Code
├── hooks/                       bloqueo de endpoints de órdenes en Claude Code
├── bin/trading-engine           lanzador del motor (cada arnés pone bin/ en el PATH)
├── bin/ml4t-ref                 copia local del código del libro (sync, status, path, url)
├── bin/*.cmd                    shims de Windows para los dos lanzadores
├── catalog/                     definiciones de referencia (YAML)
├── templates/                   plantillas experiment/ y workspace/ (generadas, risk_profile.yaml)
├── requirements.txt             entorno de investigación fijado (Python 3.12+)
└── engine/                      paquete Python (se ejecuta con bin/trading-engine)
    ├── trading_engine/core/     interfaces, esquema, errores, rutas, tiempo
    ├── trading_engine/sources/  adaptadores de datos
    ├── trading_engine/markets/  reglas de mercado
    ├── trading_engine/data/     ingesta, validación, almacenamiento, grabador
    ├── trading_engine/experiment.py  carga y validación de experimentos
    ├── trading_engine/runner.py      runner de investigación (barras, features, labels, folds, diagnósticos)
    ├── trading_engine/backtest/      simulador de barras, métricas, líneas base y backtest de estrategias de reglas
    └── tests/
```

## Workspace (un repositorio aparte, tuyo)

Los datos y los experimentos no viven en el framework. Crea un repositorio de workspace:

```
trading-lab/
├── AGENTS.md                    copia de templates/workspace/AGENTS.md (OpenCode)
├── CLAUDE.md                    copia de templates/workspace/CLAUDE.md (Claude Code)
├── risk_profile.yaml            tus reglas de riesgo personales (copia de templates/workspace/risk_profile.yaml)
├── catalog/*.yaml               opcional: agrega o sobrescribe entradas del framework por id
├── data/
│   ├── raw/{fuente}/{símbolo}/{stream}/...            descargas y grabaciones originales
│   ├── raw/binance_um_futures/recorder_events.jsonl   conexiones/desconexiones del grabador
│   └── {fuente}/{mercado}/{símbolo}/{stream}/{YYYY-MM-DD}.parquet
└── experiments/<strategy_id>/
    ├── setup.yaml               setup de trading versionado (invariantes)
    ├── training/<label>.yaml    menú de modelos por label; cada entrada es un trial
    ├── features.py              una función por familia de features
    ├── research.md              mapa de estrategia, preregistro, log de decisiones
    ├── strategy.md              (strategy-discovery) descripción de la estrategia y conclusiones
    ├── strategy.py              (strategy-discovery) `signals(bars)`: la posición deseada tras cada cierre
    ├── test_strategy.py         (strategy-discovery) pruebas de las reglas
    └── run_log/                 cada corrida, incluidas las fallidas (registry.db + predictions/)
```

Define `TRADING_LAB_HOME` con la ruta de ese repositorio. Si no, el workspace es el directorio actual.

Mantén el workspace **fuera de OneDrive, Dropbox o iCloud**: los datos ocupan gigabytes y el grabador escribe sin parar, lo que satura la sincronización y puede bloquear archivos.

Cada archivo de catálogo del workspace (`sources`, `markets`, `assets`, `timeframes`, `strategy_map`) se combina con el del framework por id: lo que declares agrega o sobrescribe entradas sin quitar el resto.

## Experimentos

Un experimento replica un caso de estudio del repositorio del libro (`case_studies/<id>/config/setup.yaml`, `config/training/<label>.yaml`, `run_log/`). Ver el skill `experiment-design`. En resumen:

- `setup.yaml` fija las invariantes: mapa de estrategia (familia, fuente de edge, modos de falla), universo, cadencia de decisión y retraso de ejecución, mapeo de score a trade, costos con barrido de costos, labels, registro de features, métrica de selección y protocolo de evaluación.
- Cambiar un parámetro mantiene la versión del setup; cambiar una mecánica la sube y exige una línea base nueva.
- Los folds walk-forward retroceden desde el holdout sellado, con un purge igual al horizonte del label. Todos los períodos son `[inicio, fin)`; las fechas de `fetch` son inclusivas.
- Cada label tiene un menú de modelos con una línea base lineal obligatoria. `check-experiment` imprime el plan de folds y el número de trials que se usa para el Deflated Sharpe.
- `research.md` contiene la hipótesis, el mecanismo económico, el preregistro y los criterios de éxito y de abandono; el motor rechaza el experimento mientras estén vacíos.

El comando `new-experiment <strategy_id>` crea uno desde `templates/experiment/` y te guía. `trading-engine run <carpeta>` entrena los menús de modelos con walk-forward y reporta diagnósticos de modelo y de señal (rank IC con inferencia HAC de `ml4t-diagnostic`). `trading-engine backtest <carpeta>` simula el `strategy.py` del experimento sobre las mismas ventanas de validación. Ninguno de los dos lee el holdout sellado.

## Instalación manual

Requiere Python 3.12 o superior. El comando `setup` del arnés prepara el entorno. A mano:

```bash
# 1. Entorno del motor con versiones fijadas (bin/trading-engine lo detecta solo)
python -m venv trading-research-framework/engine/.venv
trading-research-framework/engine/.venv/Scripts/python -m pip install -r trading-research-framework/requirements.txt   # Windows
# trading-research-framework/engine/.venv/bin/python -m pip install -r trading-research-framework/requirements.txt     # macOS/Linux
# Alternativa: tu propio intérprete en TRADING_PYTHON=/ruta/a/python

# 2. Comprobar
trading-research-framework/bin/trading-engine sources
trading-research-framework/bin/trading-engine markets
trading-research-framework/bin/trading-engine assets

# 3. Primera prueba: declara un activo en el workspace y descarga un día
export TRADING_LAB_HOME=/ruta/a/trading-lab
trading-research-framework/bin/trading-engine fetch <SYMBOL> --start <YYYY-MM-DD> --end <YYYY-MM-DD>
trading-research-framework/bin/trading-engine check-data <SYMBOL>

# 4. Grabar cotizaciones en vivo, en una terminal propia (no se pueden recuperar después)
trading-research-framework/bin/trading-engine record --symbols <símbolo>,<símbolo>
```

En Windows los lanzadores son scripts bash: `bin\trading-engine.cmd` y `bin\ml4t-ref.cmd` los ejecutan con Git Bash, que es el único requisito extra. Dentro de un arnés con el framework cargado, `bin/` queda en el PATH de cada comando de shell, así que basta con `trading-engine` y `ml4t-ref`; `trading-engine root` imprime la carpeta del framework.

Para OpenCode, usa `scripts/install.ps1` o `scripts/install.sh` (ver [Cómo usar el framework](#1-instalar-el-framework-y-preparar-el-entorno)). Para Claude Code, carga el repositorio con `--framework-dir` o desde un marketplace.

## Gestión de riesgo personal

La tolerancia al riesgo es personal, así que las reglas viven en el `risk_profile.yaml` del workspace (plantilla en `templates/workspace/`), están descritas en el skill `risk-management` y se validan con `trading-engine check-risk` o con el comando `risk-profile`:

- Sizing fraccional fijo: como máximo 1% del capital en riesgo por trade, 3% entre todos los trades abiertos, y una posición de como máximo 25% del capital.
- Kill switch: pausa de 2 horas tras 3 trades perdedores consecutivos en todo el portafolio, más una escalera de drawdown gradual (5/10/15/20/30%).
- Stop-loss, take-profit, trailing stop, break-even y cierres parciales configurables, calibrados antes de evaluar. Con `stop_loss.method: structural` la estrategia entrega en la columna `invalidation` el nivel que invalida su hipótesis (el swing low que origina un largo, el swing high de un corto), el stop queda `buffer_atr` ATR más allá y el take-profit a `reward_risk` veces la distancia real entre la entrada y el stop (2R con `reward_risk: 2`); con `method: atr` stop y objetivo son múltiplos de ATR. `backtest` simula el stop, el take-profit y el break-even (el stop se mueve, desde la barra siguiente al trigger, al nivel mínimo que cubre comisiones y slippage más el colchón `offset_atr`); si activas trailing o cierres parciales, se niega a correr hasta que existan.
- Relación beneficio/riesgo entre 1,5 y 3; toda distancia en múltiplos de ATR, nunca en unidades de precio.
- Cuenta simulada de 10.000 USC (100 USD), independiente de cualquier broker o plataforma. Las condiciones del broker las aporta el usuario.
- Las señales se investigan con volumen real, que es lo que muestra la convicción de un movimiento. El volumen de ticks solo se usa si ninguna fuente puede entregar volumen real y tú lo autorizas.

Donde una regla personal y el libro difieren, gana el libro; el skill registra cada decisión y su fuente.

## Código de referencia: Machine Learning for Trading

El skill `quantitative-trading` resume el libro. Antes de proponer una solución, el agente busca la implementación de referencia en el [repositorio del libro](https://github.com/stefan-jansen/machine-learning-for-trading) y construye sobre ella:

- `ml4t-ref sync [ref]` mantiene una copia local de solo lectura (clon parcial: el `.py` de cada notebook, los README y las configuraciones; ~40 MB). La ruta por defecto es `~/.cache/ml4t/machine-learning-for-trading`, configurable con `ML4T_REPO_DIR`. `ref` fija un commit cuando necesitas reproducibilidad.
- El agente `ml4t-code-scout` busca en esa copia y devuelve archivos, líneas, dependencias y permalinks.
- El comando `ml4t <problema>` lo encadena todo: encuentra el código y propone la solución adaptada al framework.
- La regla vive en la plantilla del workspace (`content/workspace/instructions.md`, renderizada a `templates/workspace/CLAUDE.md` y `AGENTS.md`), así que siempre aplica en el workspace, no solo cuando se activa el skill.

## Pruebas

```bash
python -m pip install -r requirements.txt
cd engine && python -m pytest -q
cd .. && python scripts/render.py --check     # los dos layouts coinciden con content/
```

## Agregar una fuente o un mercado

Lee `content/skills/add-source` y `content/skills/market-profiles` (o los skills ya renderizados). Regla: una fuente o un mercado pasa a `implemented` solo después de validar un día real, con pruebas de sus reglas.

## Límites conocidos

- El bloqueo de endpoints de órdenes existe en los dos arneses (`hooks/` en Claude Code, `.opencode/frameworks/trading/` en OpenCode) y es una protección contra accidentes, no una barrera de seguridad: cualquiera con acceso al shell puede esquivarlo. La protección real es no tener credenciales de trading en el entorno.
- `bars_per_year` y las duraciones del walk-forward asumen un calendario 24/7. Los mercados con sesiones necesitan calendarios de trading.
- Con solo trades (sin quotes) el spread no es observable. Los resultados con esa aproximación deben indicarlo.
- El funding de los perpetuos no está modelado: `check-experiment` lo advierte, y los resultados deben decir que lo excluyen.
- Las barras de ticks, de volumen y de dólares, y la ejecución `next_quote`, aún no existen: solo hay barras de tiempo.
- El take-profit se llena cuando el precio toca el objetivo (no se modela la posición en la cola de la orden límite), lo que favorece el resultado; `backtest` lo advierte en cada informe.
- `run` (fase 1) mide diagnósticos de modelo y de señal, sin simular estrategia. `backtest` simula reglas (`strategy.py`) y no simula trailing stop ni cierres parciales (se niega a correr si el perfil de riesgo los activa), ni más de un símbolo por experimento. El break-even sí se simula: al alcanzar el disparador a favor (`trigger_r` R con stops estructurales, `trigger_atr` ATR con stops en ATR), el stop pasa desde la barra siguiente al nivel que cubre costos más `offset_atr`, sin asumir orden intrabar. Resuelve el orden de stop y objetivo dentro de una barra asumiendo el peor caso (stop primero).
