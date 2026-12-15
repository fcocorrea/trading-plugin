# Resultados del descubrimiento de estrategias

Resumen de las 20 estrategias evaluadas hasta el 2026-12-15 con el flujo `/trading:discover` del plugin, sobre BTCUSDT perpetuo (Binance USD-M). Es investigación y simulación, no una recomendación de inversión. **Ninguna estrategia cumplió los criterios de rentabilidad.**

Los experimentos completos (reglas, features, tests, conclusiones y registro de ejecuciones) viven en el workspace local de investigación (`C:\trading-lab\experiments\<nombre>`), no en este repositorio. Este documento recoge sus cifras y conclusiones.

## 1. Cómo se evaluó

| Elemento | Valor |
|---|---|
| Activo y fuente | BTCUSDT perpetuo, Binance `aggTrades` (volumen real y lado agresor), 2023-10-01 a 2026-12-10 |
| Holdout sellado | 2026-10-26 a 2026-12-10: no se leyó nunca |
| Validación | Walk-forward con entrenamiento de 60 días y ventanas de validación de 30 días, purga igual al horizonte de la etiqueta |
| Ronda 1 (8 estrategias, 15m) | 4 ventanas (120 días), datos desde 2026-04-01 |
| Ronda 2 (8 estrategias, 1h y 4h) | 10 ventanas (300 días), datos desde 2025-10-01 |
| Ronda 3 (4 re-tests, ~3 años) | 30 ventanas (900 días, 2024-05-09 a 2026-10-25), datos desde 2023-10-01 |
| Cuenta simulada | 10.000 USD, riesgo del 1% por operación, tope de concentración del 25% del capital, apalancamiento 10 |
| Salidas (iguales para todas) | Stop de 2 ATR y objetivo de 3 ATR, más un tiempo máximo de permanencia propio de cada regla |
| Ejecución | Orden en la apertura de la barra siguiente; si una barra toca stop y objetivo, gana el stop |
| Costos | Comisión 0 y half spread de 1,0 bps por fill (supuesto: un broker que cobra solo spread); barrido de 0 a 50 bps |
| Fuera del modelo | Funding y swaps; los objetivos se llenan al tocarse sin costo (favorece el resultado) |

**Criterios de rentabilidad** (valores por defecto del plugin, fijados antes de correr y sin cambios): retorno neto positivo; al menos 100 trades; al menos 60% de las ventanas positivas; break-even de costos de al menos 2x el supuesto; Deflated Sharpe de al menos 0,95 con los trials acumulados; drawdown bajo el primer nivel de la escalera de riesgo; y superar al 95% de los sorteos de la misma señal con timing aleatorio y las mismas salidas.

Todas las reglas usan volumen de forma explícita y construyen sus señales con progresiones sobre una ventana declarada (variaciones acumuladas, pendientes, conteos de secuencia, razones de volumen), no con niveles de una sola barra.

## 2. Resumen de las 20 estrategias

`IC` es el IC de rangos del ridge de línea base (diagnóstico de señal con intervalo HAC). `Folds +` cuenta las ventanas de validación con retorno positivo. `Aleatorio` es el percentil de la estrategia entre 200 sorteos de la misma señal con timing aleatorio. DSR es el Deflated Sharpe con los trials registrados en ese momento.

### Ronda 1: 15m (4 ventanas)

| # | Estrategia | Trades | Neto | Break-even | Folds + | Aleatorio | DSR | IC (t) | Estado |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `trend_pullback_dry_volume_1h` | 0 | n/a | n/a | n/a | n/a | n/a | -0,079 (-1,65) | inconclusa |
| 2 | `liquidation_flush_absorption_15m` | 220 | -1,23% | 0 bps | 1/4 | 60% | 0,064 | +0,012 (0,49) | rechazada |
| 3 | `squeeze_breakout_volume_expansion_15m` | 142 | +0,42% | 1,8 bps | 2/4 | 88% | 0,338 | +0,052 (1,65) | rechazada |
| 4 | `price_flow_divergence_extreme_15m` | 121 | -0,64% | 0 bps | 1/4 | 60% | 0,063 | -0,021 (-0,59) | rechazada |
| 5 | `kalman_trend_initiation_volume_15m` | 121 | -0,68% | 0 bps | 1/4 | 67% | 0,085 | -0,074 (-2,14) | rechazada |
| 6 | `vwap_stretch_deceleration_15m` | 529 | -7,78% | 0 bps | 0/4 | 15% | 0,000 | -0,089 (-3,88) | rechazada |
| 7 | `funding_window_crowding_fade_15m` | 250 | -1,16% | 0 bps | 1/4 | 56% | 0,000 | -0,031 (-1,02) | rechazada |
| 8 | `price_flow_alignment_trend_15m` | 249 | -0,96% | 0 bps | 2/4 | 67% | 0,000 | +0,001 (0,03) | rechazada |

### Ronda 2: 1h y 4h (10 ventanas)

| # | Estrategia | Trades | Neto | Break-even | Folds + | Aleatorio | DSR | IC (t) | Estado |
|---|---|---|---|---|---|---|---|---|---|
| 9 | `breakout_volume_expansion_1h` | 242 | -1,12% | 0 bps | 3/10 | 42% | 0,008 | -0,055 (-1,29) | rechazada |
| 10 | `flow_persistence_1h` | 587 | -1,83% | 0,15 bps | 4/10 | 75% | 0,005 | +0,071 (2,09) | rechazada |
| 11 | `marubozu_volume_continuation_1h` | 184 | -0,22% | 0,70 bps | 5/10 | 76% | 0,017 | +0,080 (3,10) | rechazada |
| 12 | `climax_reversal_1h` | 218 | -12,76% | 0 bps | 2/10 | 0% | 0,000 | +0,072 (2,89) | rechazada |
| 13 | `flow_persistence_4h` | 163 | +1,06% | 2,47 bps | 5/10 | 68% | 0,240 | -0,071 (-1,39) | rechazada |
| 14 | `tsmom_volume_confirmed_4h` | 143 | +1,91% | 4,33 bps | 5/10 | 57% | 0,298 | -0,053 (-1,11) | rechazada |
| 15 | `breakout_volume_expansion_4h` | 102 | -4,12% | 0 bps | 3/10 | 15% | 0,002 | -0,036 (-0,76) | rechazada |
| 16 | `kalman_trend_initiation_volume_1h` | 108 | +1,30% | 4,18 bps | 6/10 | 64% | 0,002 | +0,082 (2,30) | rechazada |

### Ronda 3: re-test con ~3 años (30 ventanas, mismas reglas)

Las reglas, los parámetros y `features.py` son idénticos byte a byte a los de la ronda 2. Se reporta por separado el resultado en las 20 ventanas anteriores a 2025-12-31, que ninguna estrategia del workspace había visto, y en las 10 últimas, que ya se habían usado.

| # | Estrategia | Trades | Neto (30) | Primeras 20 (inéditas) | Últimas 10 | Break-even | Folds + | Aleatorio | DSR | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| 17 | `kalman_trend_initiation_volume_1h_3y` | 340 | +0,07% | -1,20% | +1,29% | 1,07 bps | 14/30 | 48% | 0,000 | rechazada |
| 18 | `tsmom_volume_confirmed_4h_3y` | 457 | -11,39% | -13,07% | +1,90% | 0 bps | 12/30 | 4% | 0,000 | rechazada |
| 19 | `flow_persistence_4h_3y` | 466 | +9,58% | +8,41% | +1,06% | 4,76 bps | 16/30 | 87% | 0,067 | rechazada |
| 20 | `marubozu_volume_continuation_1h_3y` | 602 | +11,67% | +11,93% | -0,22% | 4,97 bps | 18/30 | 99% | 0,000 | inconclusa |

## 3. Las estrategias, una por una

Todas las salidas usan stop de 2 ATR y objetivo de 3 ATR. Los identificadores de ejecución (`run`) permiten ubicar cada resultado en el registro del experimento.

### Ronda 1 (15m)

**1. `trend_pullback_dry_volume_1h`** (1h, inconclusa; run 6ae5a1c7b1ba). Continuación de tendencia tras un retroceso: pendiente de la EMA de 24 barras de al menos 1 ATR, retroceso de al menos 1 ATR desde el extremo de 24 barras con dos cierres consecutivos en contra, volumen que se contrae durante el retroceso y barra de reanudación con volumen y flujo agresor a favor. Con la cuenta inicial de 100 USD las 22 señales se descartaron por lote mínimo, porque el tope del 25% era menor que el nocional del lote mínimo de BTCUSDT; la cuenta se subió a 10.000 USD. Con los parámetros fijados generaba 3 entradas en las ventanas de validación: muy rara para validarse. *Aprendido:* cuatro filtros en conjunción dan una señal cada ~40 días en 1h.

**2. `liquidation_flush_absorption_15m`** (run 76aee2d2dc18). Contratendencia tras un barrido: movimiento de 4 barras de al menos 1,5 ATR, flujo agresor z de al menos 1 en contra, clímax de volumen y suavizado del flujo en la última barra. Bruto de -22 USD; el timing no aporta información (supera 60% de los sorteos). *Aprendido:* un barrido revierte tanto como continúa.

**3. `squeeze_breakout_volume_expansion_15m`** (run 46079529e327). Ruptura tras compresión de rango: rango reciente de 4 barras de a lo sumo 0,9 del de 48, cierre más allá del extremo de 32 barras y volumen de al menos 1,5 veces el de 48 barras. La única regla de 15m con bruto positivo (+0,82% a 0 bps), pero el break-even fue 1,8x y no llegó a 2x. *Aprendido:* la ruptura direccional tiene una ventaja bruta pequeña que los costos de 15m absorben.

**4. `price_flow_divergence_extreme_15m`** (run c8830ca7c4cb). Divergencia precio-volumen (Murphy): cierre en el extremo de 32 barras con flujo agresor acumulado de 16 barras de signo contrario; contratendencia. Bruto de -10 USD.

**5. `kalman_trend_initiation_volume_15m`** (run e8091c20030b). Inicio de tendencia medido con la pendiente filtrada de un filtro de Kalman (nivel local con tendencia lineal, solo filtrado, ruido declarado) que cruza 0,4 bps por barra, con volumen de participación de al menos 0,8. Tasa de acierto del 35,5%, por debajo del 40% que exige el 2:3.

**6. `vwap_stretch_deceleration_15m`** (run ee55f0d61fe5). Reversión al VWAP de 96 barras: cierre a 1,5 ATR o más del VWAP, desaceleración de la variación de 2 barras y volumen sin expansión. Perdió en las cuatro ventanas, con bruto de -560 USD y peor que el 85% de los sorteos aleatorios: las desviaciones respecto al VWAP siguieron de largo.

**7. `funding_window_crowding_fade_15m`** (run f4d649aa2eb8). Contratendencia una hora antes de la liquidación del funding de 8 horas (00:00, 08:00 y 16:00 UTC) cuando la variación de las últimas 8 horas es de al menos 1 ATR con flujo en el mismo sentido. Bruto nulo (-0,19 USD): no hay huella detectable en el precio. El efecto real del funding no se pudo probar porque el motor no lo modela.

**8. `price_flow_alignment_trend_15m`** (run 5e392beddd6e). Continuación cuando coinciden movimiento de 16 barras de al menos 1 ATR, flujo agresor de al menos 0,05 en el mismo sentido y volumen de participación de al menos 1. Sin ventaja (IC de +0,001): exigir que precio, flujo y volumen coincidan no añade nada al propio movimiento.

### Ronda 2 (1h y 4h)

**9. `breakout_volume_expansion_1h`** (run 3d62549b6b48). Cierre más allá del extremo de 24 barras con volumen de al menos 1,5 veces el de las 24 anteriores, sin el filtro de compresión. Bruto de +1,66 USD: sin ventaja.

**10. `flow_persistence_1h`** (run d44401ed5e6e). Persistencia del flujo agresor: z de las últimas 6 barras frente a 168 de al menos 1 y creciente. IC positivo (+0,071, p 0,037) y bruto de +0,44% a 0 bps, pero 587 trades pagan tres veces el bruto en slippage.

**11. `marubozu_volume_continuation_1h`** (run 6b673f45113e). Vela de cuerpo completo: rango de al menos 1,5 ATR, cierre en el 15% extremo del rango y volumen de al menos 1,5 veces el de las 24 barras anteriores; continuación. Con 10 ventanas quedó prácticamente en cero (-0,22%); ver el re-test (20).

**12. `climax_reversal_1h`** (run 8c85b410d649). Clímax de volumen tras al menos dos cierres consecutivos con la vela cerrando en la mitad contraria; reversión. El peor resultado de la serie: -12,76% neto y -11,81% a 0 bps, peor que todos los sorteos aleatorios.

**13. `flow_persistence_4h`** (run 29abbb16f7bd). La misma regla que la 10 en 4h. El bruto sube de +0,44% a +1,90% y los trades bajan de 587 a 163: neto +1,06% con break-even de 2,5x.

**14. `tsmom_volume_confirmed_4h`** (run c5add3e2588f). Momentum de series de tiempo: movimiento de 6 barras de al menos 1 ATR (como evento) con volumen de 3 barras frente a 24 de al menos 0,8. +1,91% neto y break-even de 4,3x con 10 ventanas; el re-test (18) lo desmiente.

**15. `breakout_volume_expansion_4h`** (run e28155945201). Como la 9 en 4h con ventana de 12 barras y razón de volumen 1,2. Bruto negativo (-359 USD): las rupturas revirtieron.

**16. `kalman_trend_initiation_volume_1h`** (run 3159a70db954). El mismo Kalman de la 5 con los parámetros que se fijaron antes de escalarlo a 15m (pendiente de 3 bps por barra, volumen 3 contra 48 de al menos 1). Cumplía 5 de 7 criterios con 10 ventanas; el re-test (17) lo desmiente.

### Ronda 3 (re-tests de ~3 años)

**17. `kalman_trend_initiation_volume_1h_3y`** (run b8a52f025d69). En las 20 ventanas inéditas pierde 1,20%; el +1,30% de las últimas diez fue suerte. Break-even de 1,07 bps: cualquier spread sobre el supuesto lo anula. El IC del ridge es muy significativo (+0,117, t 6,38), pero la regla no convierte esa predicción en beneficio.

**18. `tsmom_volume_confirmed_4h_3y`** (run 7e04f8806201). -13,07% en las ventanas inéditas y bruto negativo (-946 USD): solo supera al 4% de los sorteos aleatorios. Momentum de un día con filtro de volumen no tuvo ventaja entre 2024-05 y 2026-10.

**19. `flow_persistence_4h_3y`** (run 55105bac1251). Conserva el signo: +8,41% en las ventanas inéditas, 466 trades, tasa de acierto de 50,2% y break-even de 4,8x. No cumple: 16 de 30 ventanas positivas (53%, se exige 60%), supera al 87% de los sorteos (se exige 95%) y el Deflated Sharpe es 0,067. El IC del ridge a 24h es nulo (+0,008, p 0,78), así que el diagnóstico de señal no respalda la estrategia.

**20. `marubozu_volume_continuation_1h_3y`** (run 405e0596b09d). Pasa 6 de 7 criterios y solo falla el Deflated Sharpe. Neto de +11,67% con 602 trades, Sharpe anualizado de 0,88, drawdown de 4,0% (el peor dentro de una ventana), break-even de 4,97 bps y supera al 99% de los sorteos aleatorios. Se revisó con un agente de sesgos y otro de interpretación de resultados; ver la sección 4.

## 4. La candidata más fuerte: `marubozu_volume_continuation_1h_3y`

Estado: **inconclusa**. Los números no demuestran un edge operable.

- **Sin look-ahead.** Se revisaron la lógica aproximada de barreras en `signals`, el timing (decisión al cierre, ejecución a la apertura siguiente, stop primero, ATR de la barra anterior) y la purga. No hay fuga de información, y el holdout sigue sellado.
- **Costos: el punto decisivo.** El bruto es de unos 9 a 11 bps por ida y vuelta, del mismo tamaño que el break-even. Con un half spread real de 5 bps o más el resultado se anula (a 5 bps: -0,04%; a 10 bps: -14,4%). Los objetivos no pagan costo y el funding no está modelado. El spread real del instrumento en el broker no se ha medido.
- **Régimen.** Toda la ganancia viene de las primeras 20 ventanas (+11,93%, 13 de 20 positivas); las últimas 10 quedan planas (-0,22%). Con 10 ventanas no se distingue ruido de decaimiento.
- **Deflated Sharpe.** El motor reúne todas las pruebas registradas sobre el símbolo, de 15m, 1h y 4h, lo que infla la penalización. Aun así, incluso con un solo trial la probabilidad de Sharpe positivo es de ~0,92: un Sharpe de 0,88 en ~2,5 años no alcanza 0,95 con ningún número de trials. El 0,000 indica que la muestra es corta, no que la probabilidad de un edge real sea cero.
- **Muestra.** El error estándar del Sharpe es ~0,6; 18 de 30 ventanas positivas no se distingue de una moneda (p binomial ≈ 0,18). Las 30 ventanas son cortes de una regla fija, no 30 confirmaciones independientes.
- **Control aleatorio.** Conserva la mezcla de lados, los tiempos de permanencia y las salidas, pero entra en periodos más calmados que la señal, así que no aísla la señal de la mecánica de las barreras tras un pico de volatilidad ni de la deriva del lado largo.
- **Búsqueda.** El motor cuenta 20 trials; la búsqueda real es mayor (parámetros elegidos mirando conteos de entradas, estrategias diseñadas y no corridas, y la decisión de re-testear esta tras un resultado nulo).

## 5. Hallazgos transversales

1. **Ninguna cumple los criterios.** Las más cercanas (`marubozu_volume_continuation_1h_3y`, `flow_persistence_4h_3y`) fallan el Deflated Sharpe y no superan el 95% del timing aleatorio.
2. **Los casi aciertos con poca historia eran suerte.** `kalman_trend_initiation_volume_1h` y `tsmom_volume_confirmed_4h` parecían prometedores con 10 ventanas y se desvanecieron al probar ~3 años. Con muestras cortas un buen resultado puede aparecer por azar entre muchos intentos.
3. **Las reglas contratendencia no tuvieron ventaja bruta** (`liquidation_flush_absorption_15m`, `price_flow_divergence_extreme_15m`, `vwap_stretch_deceleration_15m`, `funding_window_crowding_fade_15m`, `climax_reversal_1h`).
4. **Los costos pesan más cuanto más corto el cadence.** Pasar la misma regla de flujo de 1h a 4h convirtió un resultado de -1,83% en +1,06% (con 163 trades en vez de 587).
5. **Un IC significativo no garantiza una estrategia.** `flow_persistence_1h`, `marubozu_volume_continuation_1h`, `climax_reversal_1h` y `kalman_trend_initiation_volume_1h_3y` tuvieron IC del ridge significativo, y las salidas fijas de 2 y 3 ATR no lo convirtieron en beneficio (la última, con un IC de +0,117).
6. **El Deflated Sharpe de 0,95 es muy exigente para estas muestras.** Ninguna estrategia estuvo cerca (máximo 0,338); bajar el umbral a 0,80 o 0,90 no habría cambiado ningún veredicto.

## 6. Limitaciones

- Un solo activo y unos 3 años de historia, con un régimen concreto.
- Costos: comisión cero y half spread de 1 bps son supuestos; el spread real del instrumento no está medido. No se modela funding ni swaps.
- Los objetivos se llenan al tocarse sin costo ni cola, lo que favorece los resultados.
- Los retornos por ventana se componen desde un capital reiniciado (10.000 USD); no son una única curva de capital continua, y el drawdown reportado es el peor dentro de una ventana.
- El tope de concentración del 25% limita el tamaño real: el riesgo efectivo por operación es bastante menor que el 1% nominal.
- Las ventanas del re-test de 3 años se solapan en un tercio con las de la ronda 2, y las 20 ventanas inéditas lo son solo para cada estrategia concreta que se re-testeó.
- Los parámetros de algunas reglas (ventanas y umbrales) se eligieron mirando solo cuántas entradas producían, sin retornos, para alcanzar el mínimo de 100 trades; está declarado en cada `strategy.md`.

## 7. Pendientes

- Medir el spread real del instrumento en el broker y repetir el barrido de costos; incluir funding o swaps.
- Dividir el PnL entre largos y cortos y hacer un control con la dirección invertida sobre los mismos disparos.
- Probar la regla congelada en otro activo líquido (por ejemplo ETHUSDT, ya viable con velas de 1 minuto) o en meses nuevos, con el número de trials declarado de antemano.
- El holdout (46 días, unos 30 trades) solo se ofrecería con el pipeline congelado y si se pide; tiene muy poco poder estadístico.
