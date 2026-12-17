# Resultados del descubrimiento de estrategias

Resumen de las 75 estrategias evaluadas hasta el 2026-12-17 con el flujo `/trading:discover` del plugin, sobre BTCUSDT, LINKUSDT y ETHUSDT perpetuos (Binance USD-M), oro OTC XAUUSDc y EURUSDc OTC (Dukascopy 1m), y el Nasdaq 100 CFD USTECc (MT5 1m). Es investigación y simulación, no una recomendación de inversión. **Ninguna estrategia cumplió los criterios de rentabilidad.** En BTC/LINK tres quedaron inconclusas con 6 de 7 criterios (20, 23 y 25) y todas fallan el mismo: el Deflated Sharpe; la ronda LINKUSDT (29 a 36) no añadió ninguna rentable. En la ronda nueva de oro (37 a 44, 900 días de validación) la mejor, la 44 (`gold_hma_trend_volume_4h`), queda **inconclusa con 6 de 7 criterios**: +8,06% neto, 214 trades, 22/30 ventanas positivas, break-even 10,4x, percentil aleatorio 98%, pero Deflated Sharpe 0,940 < 0,95; la 40 (`gold_rolling_vwap_trend_4h`) pasa 5 de 7 (+10,86% neto, 19/30 ventanas, DSR 0,881, aleatorio 88%). En la ronda de ETHUSDT (45 a 48, 900 días) la 47 (`intraday_momentum_us_session_1h`) queda **inconclusa con 6 de 7 criterios**: +10,22% neto, 111 trades, break-even de 18,95 bps y dirección confirmada por un control invertido, pero Deflated Sharpe 0,797 < 0,95. En la ronda EURUSDc (51 a 58, 8 estrategias de 1h, 900 días) las ocho quedaron **rechazadas**: ninguna tuvo neto positivo después de costos (entre -0,16% y -1,88%); la mejor en neto fue la 53 (`eurusd_asia_williams_reversion_1h`, -0,16%) y la 55 (`eurusd_vortex_trend_1h`) tuvo el mejor IC del run (+0,051, t 3,28) con neto -0,42%. En la ronda USTECc (59 a 66, ocho estrategias intradía, 1800 días, la primera con stop estructural y objetivo a 2R) la 65 (`ema_cross_trend_volume_15m`) queda **inconclusa con 5 de 7 criterios**: +2,91% neto, 175 trades, break-even 7,3x y percentil aleatorio 99%, pero 26/60 ventanas positivas y Deflated Sharpe 0,510; las otras siete quedan rechazadas. En la ronda Smart Money Concepts sobre USTECc (67 a 74, ocho estrategias intradía de 5m y 15m con las mismas 60 ventanas y el mismo stop estructural) la 68 (`bos_fvg_retrace_15m`, ruptura de estructura con fair value gap y entrada en el retroceso) queda **inconclusa con 5 de 7 criterios**: +3,36% neto, 284 trades, break-even 5,6x y percentil aleatorio 99%, pero 32/60 ventanas positivas y Deflated Sharpe 0,431; las otras siete quedan rechazadas. La 75 (`smt_divergence_sweep_reclaim_5m`, divergencia SMT con US500c como contexto, pedida por el usuario tras la ronda) queda **rechazada**: -1,89% neto, ya negativa antes de costos. Ninguna de las 75 es rentable según los criterios.

Los experimentos completos (reglas, features, tests, conclusiones y registro de ejecuciones) viven en los workspaces locales de investigación: `C:\trading-lab\experiments\<nombre>` para las estrategias 1 a 28, 45 a 50 y 59 a 75, y `C:\Users\franc\OneDrive\Escritorio\Proyectos\Trading\trading-lab\experiments\<nombre>` para las estrategias 29 a 44 y 51 a 58. No están en este repositorio. Este documento recoge sus cifras y conclusiones. La metodología de evaluación y los criterios de rentabilidad están en el [Anexo A](#anexo-a-cómo-se-evaluó).

## 1. Resultados de las 75 estrategias

| # | Estrategia | TF | Ventanas | Trades | Neto | Rentabilidad anual | Break-even | Folds + | Aleatorio | DSR | IC (t) | Estado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `trend_pullback_dry_volume_1h` | 1h | 4 | 0 | n/a | n/a | n/a | n/a | n/a | n/a | -0,079 (-1,65) | inconclusa |
| 2 | `liquidation_flush_absorption_15m` | 15m | 4 | 220 | -1,23% | -3,69% | 0 bps | 1/4 | 60% | 0,064 | +0,012 (0,49) | rechazada |
| 3 | `squeeze_breakout_volume_expansion_15m` | 15m | 4 | 142 | +0,42% | +1,28% | 1,8 bps | 2/4 | 88% | 0,338 | +0,052 (1,65) | rechazada |
| 4 | `price_flow_divergence_extreme_15m` | 15m | 4 | 121 | -0,64% | -1,93% | 0 bps | 1/4 | 60% | 0,063 | -0,021 (-0,59) | rechazada |
| 5 | `kalman_trend_initiation_volume_15m` | 15m | 4 | 121 | -0,68% | -2,05% | 0 bps | 1/4 | 67% | 0,085 | -0,074 (-2,14) | rechazada |
| 6 | `vwap_stretch_deceleration_15m` | 15m | 4 | 529 | -7,78% | -21,84% | 0 bps | 0/4 | 15% | 0,000 | -0,089 (-3,88) | rechazada |
| 7 | `funding_window_crowding_fade_15m` | 15m | 4 | 250 | -1,16% | -3,49% | 0 bps | 1/4 | 56% | 0,000 | -0,031 (-1,02) | rechazada |
| 8 | `price_flow_alignment_trend_15m` | 15m | 4 | 249 | -0,96% | -2,89% | 0 bps | 2/4 | 67% | 0,000 | +0,001 (0,03) | rechazada |
| 9 | `breakout_volume_expansion_1h` | 1h | 10 | 242 | -1,12% | -1,36% | 0 bps | 3/10 | 42% | 0,008 | -0,055 (-1,29) | rechazada |
| 10 | `flow_persistence_1h` | 1h | 10 | 587 | -1,83% | -2,22% | 0,15 bps | 4/10 | 75% | 0,005 | +0,071 (2,09) | rechazada |
| 11 | `marubozu_volume_continuation_1h` | 1h | 10 | 184 | -0,22% | -0,27% | 0,70 bps | 5/10 | 76% | 0,017 | +0,080 (3,10) | rechazada |
| 12 | `climax_reversal_1h` | 1h | 10 | 218 | -12,76% | -15,30% | 0 bps | 2/10 | 0% | 0,000 | +0,072 (2,89) | rechazada |
| 13 | `flow_persistence_4h` | 4h | 10 | 163 | +1,06% | +1,29% | 2,47 bps | 5/10 | 68% | 0,240 | -0,071 (-1,39) | rechazada |
| 14 | `tsmom_volume_confirmed_4h` | 4h | 10 | 143 | +1,91% | +2,33% | 4,33 bps | 5/10 | 57% | 0,298 | -0,053 (-1,11) | rechazada |
| 15 | `breakout_volume_expansion_4h` | 4h | 10 | 102 | -4,12% | -4,99% | 0 bps | 3/10 | 15% | 0,002 | -0,036 (-0,76) | rechazada |
| 16 | `kalman_trend_initiation_volume_1h` | 1h | 10 | 108 | +1,30% | +1,58% | 4,18 bps | 6/10 | 64% | 0,002 | +0,082 (2,30) | rechazada |
| 17 | `kalman_trend_initiation_volume_1h_3y` | 1h | 30 | 340 | +0,07% | +0,03% | 1,07 bps | 14/30 | 48% | 0,000 | +0,117 (6,38) | rechazada |
| 18 | `tsmom_volume_confirmed_4h_3y` | 4h | 30 | 457 | -11,39% | -4,79% | 0 bps | 12/30 | 4% | 0,000 | n/d | rechazada |
| 19 | `flow_persistence_4h_3y` | 4h | 30 | 466 | +9,58% | +3,78% | 4,76 bps | 16/30 | 87% | 0,067 | +0,008 (p 0,78) | rechazada |
| 20 | `marubozu_volume_continuation_1h_3y` | 1h | 30 | 602 | +11,67% | +4,58% | 4,97 bps | 18/30 | 99% | 0,000 | n/d | inconclusa |
| 21 | `asia_range_london_breakout_1h` | 1h | 30 | 264 | -4,70% | -1,93% | 0 bps | 11/30 | 24% | 0,000 | +0,101 (3,20) | rechazada |
| 22 | `ticket_size_flow_continuation_1h` | 1h | 30 | 263 | +3,20% | +1,28% | 3,72 bps | 18/30 | 80% | 0,000 | +0,014 (0,79) | rechazada |
| 23 | `failed_breakout_spring_upthrust_1h` | 1h | 30 | 432 | +9,94% | +3,92% | 5,46 bps | 18/30 | 98% | 0,000 | +0,009 (0,46) | inconclusa |
| 24 | `thin_volume_move_fade_1h` | 1h | 30 | 257 | -3,77% | -1,54% | 0 bps | 14/30 | 40% | 0,000 | +0,024 (1,36) | rechazada |
| 25 | `garch_calm_shock_continuation_1h` | 1h | 30 | 162 | +6,70% | +2,66% | 8,91 bps | 18/30 | 96% | 0,000 | +0,051 (3,25) | inconclusa |
| 26 | `round_number_fresh_break_1h` | 1h | 30 | 292 | -3,23% | -1,32% | 0 bps | 14/30 | 30% | 0,000 | +0,087 (4,38) | rechazada |
| 27 | `kalman_gap_calm_reversion_1h` | 1h | 30 | 128 | +6,48% | +2,58% | 10,86 bps | 15/30 | 92% | 0,000 | +0,060 (3,08) | rechazada |
| 28 | `hmm_stress_onset_continuation_1h` | 1h | 30 | 226 | +3,38% | +1,36% | 4,30 bps | 18/30 | 94% | 0,000 | +0,049 (3,46) | rechazada |

| 29 | `adx_daily_trend_continuation_4h` | 4h | 6 | 68 | -6,53% | -11,07% | 0 bps | 1/6 | 11% | 0,000 | +0,055 (1,36) | inconclusa |
| 30 | `aroon_daily_trend_onset_4h` | 4h | 6 | 115 | -4,39% | -7,51% | 0 bps | 3/6 | 20% | 0,000 | +0,159 (2,82) | rechazada |
| 31 | `obv_range_accumulation_4h` | 4h | 6 | 98 | -1,69% | -2,92% | 1,83 bps | 2/6 | 36% | 0,001 | +0,079 (1,26) | inconclusa |
| 32 | `stochastic_daily_momentum_sync_4h` | 4h | 6 | 110 | +2,03% | +3,55% | 10,13 bps | 4/6 | 85% | 0,026 | +0,142 (2,94) | inconclusa |
| 33 | `elder_force_index_trend_4h` | 4h | 6 | 103 | -9,09% | -15,26% | 0 bps | 2/6 | 7% | 0,000 | +0,056 (0,92) | rechazada |
| 34 | `emv_trend_ease_4h` | 4h | 6 | 106 | -2,25% | -3,88% | 2,41 bps | 2/6 | 39% | 0,000 | +0,074 (1,48) | rechazada |
| 35 | `psar_daily_trend_volume_4h` | 4h | 6 | 101 | -10,92% | -18,21% | 0 bps | 2/6 | 2% | 0,000 | +0,014 (0,48) | rechazada |
| 36 | `mfi_daily_flow_regime_4h` | 4h | 6 | 108 | -10,45% | -17,46% | 0 bps | 1/6 | 4% | 0,000 | +0,119 (3,31) | rechazada |
| 37 | `gold_regression_trend_volume_4h` | 4h | 30 | 161 | -1,24% | -0,51% | 0 bps | 11/30 | 5% | 0,269 | -0,011 (-0,35) | rechazada |
| 38 | `gold_rsi_pullback_uptrend_1h` | 1h | 30 | 208 | -1,27% | -0,52% | 0 bps | 9/30 | 14% | 0,114 | -0,123 (-5,64) | rechazada |
| 39 | `gold_keltner_breakout_trend_4h` | 4h | 30 | 163 | +5,99% | +2,39% | 10,31 bps (10,3x) | 17/30 | 74% | 0,862 | +0,022 (0,72) | inconclusa |
| 40 | `gold_rolling_vwap_trend_4h` | 4h | 30 | 246 | +10,86% | +4,27% | 12,30 bps (12,3x) | 19/30 | 88% | 0,881 | +0,038 (0,93) | inconclusa |
| 41 | `gold_bollinger_dollar_driver_4h` | 4h | 30 | 157 | +4,07% | +1,63% | 8,45 bps (8,5x) | 15/30 | 55% | 0,310 | +0,024 (0,65) | inconclusa |
| 42 | `gold_ichimoku_cloud_trend_4h` | 4h | 30 | 237 | +7,64% | +3,03% | 10,10 bps (10,1x) | 16/30 | 52% | 0,659 | +0,069 (1,93) | inconclusa |
| 43 | `gold_bollinger_rebound_reversion_4h` | 4h | 30 | 166 | +2,37% | +0,96% | 4,49 bps (4,5x) | 18/30 | 84% | 0,085 | +0,000 (0,01) | inconclusa |
| 44 | `gold_hma_trend_volume_4h` | 4h | 30 | 214 | +8,06% | +3,19% | 10,41 bps (10,4x) | 22/30 | 98% | 0,940 | +0,074 (2,30) | inconclusa |
| 45 | `btc_led_eth_residual_catchup_1h` | 1h | 30 | 367 | +4,20% | +1,68% | 2,75 bps | 17/30 | 64% | 0,692 | -0,027 (-1,63) | rechazada |
| 46 | `eth_idiosyncratic_flow_continuation_1h` | 1h | 30 | 470 | -8,96% | -3,74% | 0 bps | 13/30 | 20% | 0,044 | -0,006 (-0,28) | rechazada |
| 47 | `intraday_momentum_us_session_1h` | 1h | 30 | 111 | +10,22% | +4,03% | 18,95 bps | 18/30 | 99% | 0,797 | -0,021 (-0,78) | inconclusa |
| 48 | `flow_absorption_daily_trend_1h` | 1h | 30 | 120 | -7,69% | -3,19% | 0 bps | 5/30 | 0% | 0,000 | -0,081 (-3,39) | rechazada |
| 49 | `engulfing_volume_candle_exits_btc` | 5m / 15m / 1h | 30 | 13.815 / 4.209 / 1.116 | -40,20% / -5,44% / -15,41% | -18,82% / -2,24% / -6,56% | <1 / ~0,7 / 0 bps | 3/30 / 14/30 / 9/30 | 0% / 92% / 1% | 0,000 | n/d | rechazada |
| 50 | `volume_divergence_small_candle_btc` | 5m / 15m / 1h | 30 | 2.718 / 893 / 275 | +2,46% / -7,20% / -6,84% | +0,99% / -2,98% / -2,83% | ~1,2 / 0 / 0 bps | 16/30 / 7/30 / 9/30 | 98% / 13% / 13% | 0,000 | n/d | rechazada |
| 51 | `eurusd_pivot_rejection_1h` | 1h | 30 | 188 | -0,59% | -0,24% | 0 bps | 11/30 | 31% | 0,122 | +0,039 (2,34) | rechazada |
| 52 | `eurusd_london_fix_reversal_1h` | 1h | 30 | 222 | -1,34% | -0,55% | 0 bps | 8/30 | 2% | 0,000 | -0,000 (-0,02) | rechazada |
| 53 | `eurusd_asia_williams_reversion_1h` | 1h | 30 | 136 | -0,16% | -0,06% | 0,24 bps (0,5x) | 13/30 | 67% | 0,016 | +0,037 (2,00) | rechazada |
| 54 | `eurusd_kama_efficiency_trend_1h` | 1h | 30 | 621 | -1,24% | -0,50% | 0,03 bps (0,1x) | 10/30 | 35% | 0,001 | +0,020 (1,23) | rechazada |
| 55 | `eurusd_vortex_trend_1h` | 1h | 30 | 210 | -0,42% | -0,17% | 0 bps | 10/30 | 38% | 0,004 | +0,051 (3,28) | rechazada |
| 56 | `eurusd_ultimate_oscillator_reversal_1h` | 1h | 30 | 232 | -1,88% | -0,77% | 0 bps | 9/30 | 0% | 0,000 | -0,013 (-0,82) | rechazada |
| 57 | `eurusd_gold_dollar_driver_1h` | 1h | 30 | 328 | -1,50% | -0,61% | 0 bps | 11/30 | 5% | 0,000 | +0,010 (0,67) | rechazada |
| 58 | `eurusd_trix_momentum_1h` | 1h | 30 | 180 | -0,29% | -0,12% | 0,15 bps (0,3x) | 13/30 | 42% | 0,000 | +0,010 (0,63) | rechazada |
| 59 | `orb_nasdaq_us_open_15m` | 15m | 60 | 554 | +1,80% | +0,36% | 1,04 bps (2,1x) | 32/60 | 83% | 0,647 | -0,040 (-1,71) | rechazada |
| 60 | `gap_fade_thin_open_volume_15m` | 15m | 60 | 169 | -1,42% | -0,29% | 0 bps | 18/60 | 12% | 0,042 | n/d (falló) | rechazada |
| 61 | `double_bottom_top_volume_neckline_5m` | 5m | 60 | 220 | -2,03% | -0,42% | 0 bps | 24/60 | 6% | 0,002 | -0,006 (-0,30) | rechazada |
| 62 | `rsi_divergence_swing_volume_5m` | 5m | 60 | 200 | -0,58% | -0,12% | 0 bps | 23/60 | 49% | 0,017 | n/d (falló) | rechazada |
| 63 | `gap_and_go_open_volume_confirmation_15m` | 15m | 60 | 177 | +1,02% | +0,21% | 1,83 bps (3,7x) | 28/60 | 87% | 0,353 | n/d | rechazada |
| 64 | `session_vwap_trend_pullback_15m` | 15m | 60 | 123 | -2,01% | -0,41% | 0 bps | 21/60 | 6% | 0,001 | +0,022 (1,15) | rechazada |
| 65 | `ema_cross_trend_volume_15m` | 15m | 60 | 175 | +2,91% | +0,58% | 3,66 bps (7,3x) | 26/60 | 99% | 0,510 | -0,001 (-0,06) | inconclusa |
| 66 | `prior_close_strength_continuation_15m` | 15m | 60 | 128 | -2,10% | -0,43% | 0 bps | 22/60 | 1% | 0,000 | n/d | rechazada |
| 67 | `prior_day_sweep_choch_5m` | 5m | 60 | 140 | -2,00% | -0,41% | 0 bps | 22/60 | 4% | 0,000 | +0,004 (0,23) | rechazada |
| 68 | `bos_fvg_retrace_15m` | 15m | 60 | 284 | +3,36% | +0,67% | 2,78 bps (5,6x) | 32/60 | 99% | 0,431 | n/d (falló) | inconclusa |
| 69 | `bos_order_block_retest_15m` | 15m | 60 | 278 | +0,95% | +0,19% | 1,16 bps (2,3x) | 27/60 | 88% | 0,047 | -0,012 (-0,36) | rechazada |
| 70 | `equal_lows_highs_sweep_reversal_5m` | 5m | 60 | 132 | -1,06% | -0,22% | 0 bps | 14/60 | 4% | 0,000 | n/d (falló) | rechazada |
| 71 | `htf_bias_discount_choch_5m` | 5m | 60 | 126 | +0,27% | +0,05% | 0,89 bps (1,8x) | 22/60 | 80% | 0,000 | -0,004 (-0,33) | rechazada |
| 72 | `inverse_fvg_reclaim_15m` | 15m | 60 | 290 | -3,37% | -0,69% | 0 bps | 20/60 | 4% | 0,000 | +0,010 (0,49) | rechazada |
| 73 | `judas_swing_midnight_open_5m` | 5m | 60 | 298 | +1,23% | +0,25% | 1,25 bps (2,5x) | 29/60 | 91% | 0,000 | -0,055 (-3,38) | rechazada |
| 74 | `silver_bullet_fvg_5m` | 5m | 60 | 436 | +1,05% | +0,21% | 0,92 bps (1,8x) | 26/60 | 93% | 0,000 | -0,052 (-1,25) | rechazada |
| 75 | `smt_divergence_sweep_reclaim_5m` | 5m | 60 | 513 | -1,89% | -0,39% | 0 bps | 22/60 | 16% | 0,000 | -0,014 (-1,12) | rechazada |

- **TF** es la temporalidad de las barras. **Ventanas** son las ventanas de validación: en las estrategias 1 a 28 son de 30 días (4 son 120 días, 10 son 300 días y 30 son 900 días); en las estrategias 29 a 36 son 6 ventanas de 35 días = 210 días (2026-02-03 a 2026-08-31) sobre LINKUSDT.
- **Neto** es el retorno neto de costos compuesto sobre todas las ventanas.
- **Rentabilidad anual** proyecta el neto a un año con `(1 + neto)^(365 / días de validación) - 1`, es decir, repitiendo el mismo ritmo de crecimiento compuesto. Con 4 ventanas (120 días) la proyección multiplica el ruido por más de tres; las de 30 ventanas son las más fiables; en las de 6 ventanas (210 días) la cifra anual también es una extrapolación ruidosa. Mantiene todos los supuestos de costos y simulación del Anexo A.
- **Break-even** es el costo máximo por lado, en bps, con el que el neto sigue siendo positivo.
- **Folds +** cuenta las ventanas de validación con retorno estrictamente positivo (las ventanas sin operaciones no cuentan; la 25 y la 27 tienen 2 cada una).
- **Aleatorio** es el percentil de la estrategia entre 200 sorteos de la misma señal con timing aleatorio.
- **DSR** es el Deflated Sharpe con los trials registrados en ese momento (en las estrategias 21 a 28 eran 21 a 28 los backtests registrados sobre BTCUSDT). En las estrategias 29 a 36 son 25 a 32 los backtests registrados sobre LINKUSDT (incluye los 24 backtests de las 16 estrategias previas de ese workspace).
- **IC (t)** es el IC de rangos del ridge de línea base (diagnóstico de señal con intervalo HAC). `n/d` indica que el valor no está recogido en este documento.
- Las estrategias 29 a 36 usan velas de 4h con una vista de 1d (cerrada o en formación según la regla) sobre LINKUSDT perpetuo; costos maker 2 / taker 5 bps más 1,0 bps de half spread estimado por fill, stop 2 ATR, objetivo 4 ATR y break-even a 2 ATR que cubre costos (perfil de riesgo del 2026-12-14); el funding no se modela y los resultados lo excluyen. El IC (t) de esas filas es el IC de rangos del ridge de línea base sobre `fwd_ret_24h` con período semanal (31 períodos), no el de una feature individual.
- Las 16 estrategias previas del workspace LINKUSDT (8 de 1h el 2026-12-13 y 8 de 4h el 2026-12-14) están documentadas en `DISCOVERY_RUN_2026-12-13.md` y `DISCOVERY_RUN_2026-12-14.md` de ese workspace y no se duplican en esta tabla.
- Las estrategias 37 a 44 son la ronda de oro XAUUSDc (OTC CFD, bróker Exness cuenta Cent; datos Dukascopy XAUUSD de 1 minuto en velas de 4h; la 38 en 1h; la 41 usa EURUSDc solo como contexto cross-asset). Tienen 30 ventanas de validación de 30 días = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01 y holdout [2026-09-01, 2026-12-15) sellado y nunca leído. Volumen: proxy de actividad/ticks (`volume_ticks`) autorizado por el usuario (el oro OTC no tiene volumen real gratuito); costos maker 0,5 / taker 0,5 bps más 0,5 bps de half spread estimado por fill, stop 2 ATR, objetivo 4 ATR, break-even a 2 ATR, cuenta 22.484,66 USC = 224,85 USD, contrato 1,0 oz/lote, lote mínimo 0,01; swaps no modelados y excluidos. El DSR de las filas 37 a 44 usa los trials registrados en ese momento (37: 1; 38: 2; 39: 3; 40: 4; 41: 5; 42: 6; 43: 7; 44: 8 backtests de oro). El IC (t) de esas filas es el del último run de ridge de línea base tras corregir `features.py` (se eliminó la columna de timestamp que se había colado como feature en los primeros runs de 37 a 40; los backtests no cambiaron). Estado: rechazada si el neto es negativo con >=100 trades; inconclusa si el neto es positivo pero falla algún criterio. Las estrategias 43 y 44 se preseleccionaron con simulaciones en el período pre-validación [2020-01-01, 2024-03-15) sin leer ventanas de validación; esa búsqueda extra se declara en su `research.md` y NO está contada en el DSR del motor, por lo que su DSR es optimista.
- Las estrategias 45 a 48 son la ronda de ETHUSDT perpetuo (Binance `aggTrades`, volumen real y lado agresor, guardado como velas de 1 minuto), en el workspace `C:\trading-lab` y con el mismo esquema que la ronda 4 de BTCUSDT: 30 ventanas de 30 días = 900 días (2024-05-09 a 2026-10-25), datos desde 2023-10-01, holdout [2026-10-26, 2026-12-11) sellado y nunca leído, comisión 0 y 1,0 bps de half spread, stop 2 ATR y objetivo 3 ATR, cuenta de 10.000 USD y contrato de Binance USD-M (lote mínimo y paso de 0,001). Presupuesto de 4 declarado antes de empezar. El DSR usa los backtests registrados sobre ETHUSDT en ese momento (45: 1; 46: 2; 47: 3; 48: 4): el motor cuenta por símbolo y no descuenta las 28 pruebas sobre BTCUSDT en los mismos 900 días, un activo muy correlacionado, por lo que esos DSR son optimistas (ver Anexo B5). La 45 y la 46 leen BTCUSDT solo como contexto (no se opera ni se simula). Neto de las primeras 20 ventanas y de las últimas 10: 45, +4,00% y +0,19%; 46, -7,33% y -1,78%; 47, +5,77% y +4,22%; 48, -8,39% y +0,77% (varias ventanas de la 48 sin operaciones).
- La estrategia 49 es una regla propuesta por el usuario y probada como exploración en tres temporalidades; cada celda de su fila da los valores de 5m / 15m / 1h. Sus salidas son propias de cada operación (stop en la apertura de la vela envolvente y objetivo al doble de esa distancia, sin break-even ni salida por tiempo), por lo que no se corrió con `trading-engine backtest`, que solo simula salidas en ATR, sino con un script (`backtest_engulfing.py` en su carpeta) que reutiliza los datos, las 30 ventanas de BTCUSDT, los costos (comisión 0 y 1,0 bps de half spread), el tamaño de posición, el kill switch y el simulador del motor. Cuando una vela toca el stop y el objetivo, los trades guardados deciden cuál llegó primero. No quedó registrada en el `run_log` del motor; su DSR se calculó con los 28 backtests de BTCUSDT más ella (29 trials). No tiene IC porque no se corrió el diagnóstico de señal. **Aleatorio** compara con velas al azar operadas en la dirección de su color, con las mismas salidas.
- La estrategia 50 también es una regla propuesta por el usuario y probada como exploración en 5m / 15m / 1h, con el mismo tipo de script (`backtest_volume_divergence.py` en su carpeta), los mismos datos, ventanas y costos, y la resolución por trades de las velas que tocan stop y objetivo. A diferencia de la 49, usa las salidas del perfil de riesgo vigente (stop 2 ATR, objetivo 4 ATR, break-even a 2 ATR). Su DSR suma a los 28 backtests de BTCUSDT las variantes previas corridas fuera del motor (32, 33 y 34 trials). **Aleatorio** compara con velas al azar operadas en contra de su color, con las mismas salidas.
- Las estrategias 51 a 58 son la ronda EURUSDc del 2026-12-16 (OTC CFD, bróker Exness cuenta Cent; datos Dukascopy EURUSD de 1 minuto en velas de 1h; la 57 usa XAUUSDc solo como contexto cross-asset, nunca operado ni simulado). Tienen 30 ventanas de validación de 30 días = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01, etiqueta `fwd_ret_4h`, holdout [2026-09-01, 2026-12-15) sellado y nunca leído. Volumen: proxy de actividad/ticks (`volume_ticks`) autorizado por el usuario; costos maker 0,25 / taker 0,25 bps más 0,25 bps de half spread estimado por fill (0,5 bps por lado en órdenes de mercado, ~1,8x el spread vivo de 6 puntos leído en MT5), stop 2 ATR, objetivo 4 ATR, break-even a 2 ATR, cuenta 22.484,66 USC = 224,85 USD, contrato EURUSDc 1000 EUR/lote, lote mínimo 0,01, paso 0,01, máximo 200, swap_long -5,8 / swap_short 0,0 leídos de `symbol_info` de MT5 el 2026-12-16; swaps no modelados y excluidos. El DSR de las filas 51 a 58 usa los trials registrados en EURUSDc en ese momento (51: 1; 52: 2; 53: 3; 54: 4; 55: 5; 56: 6; 57: 7; 58: 8 backtests). Las ocho quedaron **rechazadas** (neto negativo con >=100 trades): 53, 54, 55 y 58 tuvieron bruto positivo pero menor que los costos, y 51, 52, 56 y 57 perdieron antes de costos. El primer run de diagnóstico de la 57 (`254c5aab5dba`) falló por NaN en las correlaciones y se corrigió con `fill_nan(None)` antes de correr su backtest; el run fallido queda en `run_log/`. Los parámetros se fijaron con conteos de frecuencia en pre-validación [2022-09-01, 2024-03-15) sin leer retornos.
- Las estrategias 59 a 66 son la ronda USTECc del 2026-12-17 (Nasdaq 100 CFD OTC, bróker Exness cuenta Cent; velas de 1 minuto exportadas del MT5 del usuario, 2019-07-16 a 2026-12-15, en velas de 15m, la 61 y la 62 en 5m), en el workspace `C:\trading-lab`. Son las primeras con **stop estructural**, la regla de riesgo que el usuario fijó ese día: cada estrategia entrega el nivel que invalida su hipótesis (columna `invalidation`), el motor pone el stop 0,25 ATR más allá, el objetivo a 2 veces la distancia real entre la entrada y el stop (2R) y el break-even a 1R. Todas operan solo la sesión de contado de Nueva York (09:30-16:00, con horario de verano) y cierran a las 15:45, sin posiciones nocturnas ni swap. Tienen 60 ventanas de validación de 30 días = 1800 días (2021-07-12 a 2026-06-16), datos desde 2019-07-16, etiqueta `fwd_ret_1h`, holdout [2026-06-16, 2026-12-16) sellado y nunca leído. Volumen: ticks del feed de MT5 (`volume_ticks`); comisión 0 y 0,5 bps de half spread supuesto por fill (MT5 muestra un spread constante de 1,12 puntos, ~0,38 bps, solo desde 2026-09-29); cuenta de 10.000 USD con riesgo del 1% y tope de concentración del 25%, que fija el tamaño (el riesgo efectivo por operación es bastante menor que el 1%); contrato USTECc de MT5 (lote mínimo 0,05, paso 0,01, 1,00 lote = 0,01 unidades del índice). El DSR usa los backtests registrados sobre USTECc en ese momento (59: 1; 60: 2; 61: 3; 62: 4; 63: 5; 64: 6; 65: 7; 66: 8). **IC (t)**: en la 60 y la 62 el ridge no pudo entrenar (las features existen solo en la barra de decisión y el fold 1 tenía 15 a 40 filas, menos de las 50 que exige el motor; el run fallido queda registrado); en la 63 y la 66 el IC es indefinido porque sus features son constantes dentro del día y el motor calcula el IC día por día. **Estado:** rechazada si el neto es negativo, o si es positivo pero la señal no supera al control aleatorio al 95% (59 y 63); inconclusa si el neto es positivo y supera al aleatorio pero falla otro criterio (65). Los umbrales de 61 a 65 se ajustaron antes de correr contando solo entradas (sin retornos) para llegar a unos 100 trades en validación; cada ajuste está en el registro de decisiones de su `research.md`. Neto de las primeras 30 ventanas y de las últimas 30 en la 65: +1,83% y +1,06%.
- Las estrategias 67 a 74 son la ronda **Smart Money Concepts** (SMC) sobre USTECc del 2026-12-17, pedida por el usuario, con el mismo esquema que la ronda 59 a 66: mismos datos, mismas 60 ventanas de validación de 30 días (2021-07-12 a 2026-06-16), holdout [2026-06-16, 2026-12-16) sellado y nunca leído, etiqueta `fwd_ret_1h`, volumen de ticks, comisión 0 y 0,5 bps de half spread supuesto, stop estructural (nivel de invalidación + 0,25 ATR), objetivo 2R, break-even a 1R, solo sesión de contado de Nueva York y plano a las 15:45. Cuatro operan en 15m y cuatro en 5m (la 71 lee además la estructura de 1h cerrada con `mtf.on_closed`). Los conceptos SMC (barrido de liquidez, cambio de carácter, ruptura de estructura, fair value gap, order block, mínimos iguales, premium/discount, power of three y Silver Bullet) no tienen código de referencia en el libro de ML4T; sus definiciones causales son propias (swings de 5 velas confirmados al cerrar la segunda vela posterior) y están en cada `features.py`. A diferencia de la ronda anterior, la emulación de barreras mide R desde la apertura siguiente (el fill) y lleva el break-even al nivel que cubre costos, como el motor. El DSR usa los backtests registrados sobre USTECc en ese momento (67: 9; 68: 10; ...; 74: 16). **IC (t)**: en la 68 y la 70 el ridge no pudo entrenar (las features existen solo mientras hay un setup activo y algunos folds tienen menos de 50 filas); el run fallido queda registrado. **Estado:** mismo criterio que la ronda 59 a 66. Dos reglas se ajustaron antes de correr contando solo entradas: la 67 amplió la ventana de decisión de 12:30 a 14:45 (73 entradas antes del holdout) y la 71 pasó de 15m a 5m y ancló el rango de 1h al swing protegido del BOS (10 entradas en 15m). Neto de las primeras 30 ventanas y de las últimas 30: 67, -1,61% y -0,41%; 68, +1,92% y +1,38%; 69, +2,09% y -1,16%; 70, -0,49% y -0,58%; 71, -0,45% y +0,71%; 72, -0,21% y -3,13%; 73, +1,26% y -0,08%; 74, +1,21% y -0,11%.
- La estrategia 75 la pidió el usuario después de la ronda 67 a 74, con los datos de US500c (S&P 500 CFD de Exness) exportados de su MT5 el 2026-12-17 con el mismo exportador de solo lectura (2019-07-16 a 2026-12-15, 2.710 días, volumen de ticks) y declarados en el catálogo como activo de contexto: US500c nunca se opera ni se simula, solo confirma (o no) el barrido de USTECc en la misma vela de 5m (unión por hora de cierre exacta). Mismo esquema que la ronda 67 a 74; su DSR cuenta 17 backtests sobre USTECc. Neto de las primeras 30 ventanas y de las últimas 30: -1,34% y -0,56%.

- En las estrategias 21 a 28 (ronda 4, estrategias nuevas sobre los 3 años completos) el neto de las primeras 20 ventanas y el de las últimas 10 son, respectivamente: 21, -1,17% y -3,57%; 22, +1,45% y +1,72%; 23, +7,78% y +2,00%; 24, +0,01% y -3,77%; 25, +3,79% y +2,81%; 26, -2,42% y -0,83%; 27, +6,19% y +0,28%; 28, +7,33% y -3,68%. Las 30 ventanas son las mismas que usaron las estrategias 17 a 20; las 10 últimas ya las habían visto las rondas 2 y 3.
- En las estrategias 17 a 20 (re-test de ~3 años con las reglas de 14, 16, 10 y 11) el neto de las primeras 20 ventanas, que ninguna estrategia del workspace había visto, y el de las últimas 10 son, respectivamente: 17, -1,20% y +1,29%; 18, -13,07% y +1,90%; 19, +8,41% y +1,06%; 20, +11,93% y -0,22%.

## 2. Detalle de las estrategias

Las estrategias 1 a 28 operan BTCUSDT perpetuo (Binance USD-M) y salen con stop de 2 ATR y objetivo de 3 ATR, más un tiempo máximo de permanencia propio de cada regla; las 29 a 36 operan LINKUSDT perpetuo (Binance USD-M) con stop de 2 ATR, objetivo de 4 ATR y break-even a 2 ATR que cubre costos; las 37 a 44 operan XAUUSDc OTC (Dukascopy 1m) con stop 2 ATR, objetivo 4 ATR, break-even 2 ATR, costos maker 0,5 / taker 0,5 bps + 0,5 bps half spread estimado y volumen proxy de ticks; las 51 a 58 operan EURUSDc OTC (Dukascopy 1m) con stop 2 ATR, objetivo 4 ATR, break-even 2 ATR, costos maker 0,25 / taker 0,25 bps + 0,25 bps half spread estimado y volumen proxy de ticks (la 57 lee XAUUSDc solo como contexto); las 59 a 66 operan USTECc OTC (MT5 1m) solo en la sesión de contado de Nueva York, con stop estructural (el nivel de invalidación de cada regla más 0,25 ATR), objetivo 2R, break-even a 1R, cierre a las 15:45, comisión 0 + 0,5 bps de half spread supuesto y volumen de ticks. El identificador `run` permite ubicar cada resultado en el registro del experimento.

### 1. `trend_pullback_dry_volume_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Continuación de tendencia tras un retroceso: pendiente de la EMA de 24 barras de al menos 1 ATR, retroceso de al menos 1 ATR desde el extremo de 24 barras con dos cierres consecutivos en contra, volumen que se contrae durante el retroceso y barra de reanudación con volumen y flujo agresor a favor. Con los parámetros fijados genera 3 entradas en las ventanas de validación, una señal cada ~40 días: demasiado rara para validarse.
- **Run:** 6ae5a1c7b1ba

### 2. `liquidation_flush_absorption_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Contratendencia tras un barrido: movimiento de 4 barras de al menos 1,5 ATR, flujo agresor z de al menos 1 en contra, clímax de volumen y suavizado del flujo en la última barra.
- **Run:** 76aee2d2dc18

### 3. `squeeze_breakout_volume_expansion_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Ruptura tras compresión de rango: rango reciente de 4 barras de a lo sumo 0,9 del de 48, cierre más allá del extremo de 32 barras y volumen de al menos 1,5 veces el de 48 barras.
- **Run:** 46079529e327

### 4. `price_flow_divergence_extreme_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Divergencia precio-volumen (Murphy): cierre en el extremo de 32 barras con flujo agresor acumulado de 16 barras de signo contrario; operación contratendencia.
- **Run:** c8830ca7c4cb

### 5. `kalman_trend_initiation_volume_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Inicio de tendencia medido con la pendiente filtrada de un filtro de Kalman (nivel local con tendencia lineal, solo filtrado, ruido declarado) que cruza 0,4 bps por barra, con volumen de participación de al menos 0,8.
- **Run:** e8091c20030b

### 6. `vwap_stretch_deceleration_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Reversión al VWAP de 96 barras: cierre a 1,5 ATR o más del VWAP, desaceleración de la variación de 2 barras y volumen sin expansión.
- **Run:** ee55f0d61fe5

### 7. `funding_window_crowding_fade_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Contratendencia una hora antes de la liquidación del funding de 8 horas (00:00, 08:00 y 16:00 UTC) cuando la variación de las últimas 8 horas es de al menos 1 ATR con flujo en el mismo sentido. El efecto real del funding no se pudo probar porque el motor no lo modela.
- **Run:** f4d649aa2eb8

### 8. `price_flow_alignment_trend_15m`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 15m
- **Descripción:** Continuación cuando coinciden movimiento de 16 barras de al menos 1 ATR, flujo agresor de al menos 0,05 en el mismo sentido y volumen de participación de al menos 1.
- **Run:** 5e392beddd6e

### 9. `breakout_volume_expansion_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura: cierre más allá del extremo de 24 barras con volumen de al menos 1,5 veces el de las 24 anteriores, sin el filtro de compresión de la estrategia 3.
- **Run:** 3d62549b6b48

### 10. `flow_persistence_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Persistencia del flujo agresor: z de las últimas 6 barras frente a 168 de al menos 1 y creciente; continuación en el mismo sentido.
- **Run:** d44401ed5e6e

### 11. `marubozu_volume_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Vela de cuerpo completo: rango de al menos 1,5 ATR, cierre en el 15% extremo del rango y volumen de al menos 1,5 veces el de las 24 barras anteriores; continuación.
- **Run:** 6b673f45113e

### 12. `climax_reversal_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Clímax de volumen tras al menos dos cierres consecutivos con la vela cerrando en la mitad contraria; reversión.
- **Run:** 8c85b410d649

### 13. `flow_persistence_4h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** La misma regla de persistencia del flujo agresor que la estrategia 10, aplicada a barras de 4h.
- **Run:** 29abbb16f7bd

### 14. `tsmom_volume_confirmed_4h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** Momentum de series de tiempo: movimiento de 6 barras de al menos 1 ATR (como evento) con volumen de 3 barras frente a 24 de al menos 0,8; continuación.
- **Run:** c5add3e2588f

### 15. `breakout_volume_expansion_4h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** La ruptura con expansión de volumen de la estrategia 9 en 4h, con ventana de 12 barras y razón de volumen de 1,2.
- **Run:** e28155945201

### 16. `kalman_trend_initiation_volume_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** El mismo filtro de Kalman de la estrategia 5, con los parámetros que se fijaron antes de escalarlo a 15m: pendiente filtrada de 3 bps por barra y volumen de 3 barras contra 48 de al menos 1.
- **Run:** 3159a70db954

### 17. `kalman_trend_initiation_volume_1h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Re-test de la estrategia 16 con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** b8a52f025d69

### 18. `tsmom_volume_confirmed_4h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** Re-test de la estrategia 14 (momentum de un día con filtro de volumen) con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** 7e04f8806201

### 19. `flow_persistence_4h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 4h
- **Descripción:** Re-test de la estrategia 13 (persistencia del flujo agresor) con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** 55105bac1251

### 20. `marubozu_volume_continuation_1h_3y`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Re-test de la estrategia 11 (vela marubozu con volumen, continuación) con ~3 años de historia (30 ventanas). Reglas, parámetros y `features.py` idénticos byte a byte.
- **Run:** 405e0596b09d

### 21. `asia_range_london_breakout_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura del rango de la sesión asiática (00:00 a 08:00 UTC) en las cuatro primeras horas de Londres: cierre de las 09:00 a 12:00 UTC más allá del máximo o mínimo asiático con volumen de al menos 1,5 veces la media horaria asiática; continuación, una operación al día como máximo.
- **Run:** 365a18892daf

### 22. `ticket_size_flow_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Huella de flujo informado por el tamaño del ticket: notional medio por operación de las últimas 3 barras al menos 1,2 veces el de las 168 anteriores y desequilibrio del flujo agresor de 3 barras de al menos 0,10 en un lado; continuación en el sentido del flujo. Usa el recuento de operaciones (`n_trades`), un campo que ninguna estrategia anterior usaba.
- **Run:** 8b28996a651e

### 23. `failed_breakout_spring_upthrust_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura fallida (spring y upthrust de Wyckoff): la barra perfora el mínimo (o máximo) de las 48 barras anteriores, cierra de vuelta dentro del rango, en la mitad que rechaza, con volumen de al menos 1,5 veces el de las 24 anteriores; se opera la reversión.
- **Run:** e9cc4da9b2f2

### 24. `thin_volume_move_fade_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Regla de volumen de Murphy: movimiento acumulado de 6 barras de al menos 2 ATR con volumen medio de esas barras de a lo sumo 0,85 veces el de las 48 anteriores; se opera en contra del movimiento.
- **Run:** c2356174f66f

### 25. `garch_calm_shock_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Shock de información desde un régimen calmo: retorno horario estandarizado por la volatilidad de un GARCH(1,1) congelado (parámetros ajustados con datos anteriores a la primera ventana de validación) de al menos 3 unidades, con pronóstico de volatilidad en o bajo su mediana semanal y volumen de al menos 1,5 veces el de las 24 barras anteriores; continuación.
- **Run:** dce3b75e4fa9

### 26. `round_number_fresh_break_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Ruptura de un nivel psicológico: cierre a menos de 1 ATR más allá de un múltiplo de 2.500 USD tras 12 cierres al otro lado, con volumen de al menos 1,5 veces el de las 24 anteriores; continuación.
- **Run:** e023778f19e9

### 27. `kalman_gap_calm_reversion_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Reversión al nivel filtrado: distancia del precio al nivel de un filtro de Kalman (tendencia lineal local, solo filtrado) de al menos 1,5 unidades de volatilidad GARCH, en régimen calmo y con volumen sin expansión; se opera hacia el nivel filtrado.
- **Run:** ac5b1ce5296f

### 28. `hmm_stress_onset_continuation_1h`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 1h
- **Descripción:** Cambio de régimen medido con un HMM gaussiano de 2 estados congelado: la probabilidad filtrada de estrés sube a 0,8 o más tras 12 barras con probabilidad de 0,4 o menos, con volumen de al menos 1,5 veces el de las 24 anteriores; continuación en el sentido de la barra de inicio. Es una comprobación de robustez declarada de la 25, no evidencia independiente.
- **Run:** cbc5b8f7b7f7


### 29. `adx_daily_trend_continuation_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** ADX/DMI de Wilder: régimen diario con ADX >= 20 y +DI/-DI del mismo signo; en 4h el spread +DI/-DI en el mismo sentido y volumen de 3 barras >= 0,8 veces la media de 24; estado continuo largo/corto.
- **Run:** c314a5ad7420

### 30. `aroon_daily_trend_onset_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Aroon(25) diario y de 4h: oscilador diario y de 4h del mismo signo (extremo reciente a favor) con volumen de 3 barras >= 0,8 veces la media de 24; continuación en estado.
- **Run:** 63d2d14708ee

### 31. `obv_range_accumulation_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada y barra diaria en formación
- **Descripción:** OBV de 4h: pendiente de 12 barras en el sentido de la tendencia EMA-20 diaria cerrada, rango de 12 barras <= 4 ATR y ritmo de volumen del día en formación >= 0,7 del día anterior a la misma altura; acumulación dentro de rango.
- **Run:** 58cd80fd43c2

### 32. `stochastic_daily_momentum_sync_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Stochastic lento 14,3/3 en diario cerrado y en 4h: %K > %D en ambos, %K de 4h > 50 y volumen de 3 barras >= 0,8 veces la media de 24; sincronía de impulso.
- **Run:** f9b8b5d073ca

### 33. `elder_force_index_trend_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Elder Force Index normalizado (EMA-13 de la variación de cierre por volumen): tendencia EMA-20 diaria cerrada, fuerza normalizada > 0 y creciente en 3 barras y volumen de 3 barras >= 0,8 veces la media de 24.
- **Run:** 437d06cc0fed

### 34. `emv_trend_ease_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Ease of Movement suavizado de 14 barras: tendencia EMA-20 diaria cerrada, EMV > 0 y creciente en 4 barras con volumen de 3 barras <= 1,5 veces la media de 24; movimiento fácil sin clímax.
- **Run:** da981ff57be1

### 35. `psar_daily_trend_volume_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Parabolic SAR (paso 0,02, máximo 0,2) de 4h: dirección del SAR alineada con la tendencia EMA-20 diaria cerrada y volumen de 3 barras >= 0,8 veces la media de 24.
- **Run:** 836f9c41a817

### 36. `mfi_daily_flow_regime_4h`

- **Activo:** LINKUSDT perpetuo
- **Temporalidad:** 4h con vista diaria cerrada
- **Descripción:** Money Flow Index de 14 períodos en diario cerrado y en 4h: ambos del mismo lado de 50 y MFI de 4h por encima/debajo de su media de 24 barras; régimen de flujo ponderado por volumen.
- **Run:** 67b5f4bb22a7

### 37. `gold_regression_trend_volume_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h
- **Descripción:** Tendencia con regresión lineal: pendiente OLS de 30 barras operadas de 4h y su cambio en 6 barras, R² >= 0,5, posición del cierre en el rango de 24 barras (>= 0,75 largo, <= 0,25 corto) y volumen de 3 barras >= 1,1 veces la media de 24; estado largo/corto, stop 2 ATR y objetivo 4 ATR.
- **Run:** `f1cd9235a37a`

### 38. `gold_rsi_pullback_uptrend_1h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (solo largo, sesión 07:00-17:00 UTC)
- **Descripción:** Retroceso RSI de Wilder(14) <= 50 con giro de 3 barras >= 0 y volumen ordenado (3/24 <= 1,0) dentro de tendencia alcista (cierre sobre EMA120 operada y pendiente de 24 barras > 0); estado largo hasta 12 barras operadas, salida forzada al cierre de sesión; stop 2 ATR y objetivo 4 ATR.
- **Run:** `481ae91e52b2`

### 39. `gold_keltner_breakout_trend_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Ruptura del canal de Keltner (cierre sobre EMA10 + 1,2 ATR10) con volumen de 3 barras >= 1,0 veces la media de 24; estado largo enganchado hasta que el cierre cae bajo la EMA10; stop 2 ATR y objetivo 4 ATR.
- **Run:** `e2a014035389`

### 40. `gold_rolling_vwap_trend_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Tendencia sobre VWAP móvil de 40 barras operadas con precio ponderado por volumen: cierre sobre el VWAP, pendiente de 6 barras > 0 y volumen 3/24 >= 1,0 enganchan el estado largo hasta cierre bajo el VWAP o pendiente <= 0; stop 2 ATR y objetivo 4 ATR.
- **Run:** `73a1dc5b22ca`

### 41. `gold_bollinger_dollar_driver_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m) con EURUSDc como contexto cross-asset (no operado)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Estado largo con Bollinger %B(20, 2σ) > 0,7 y subida de 3 barras, volumen 3/24 >= 1,0, retorno de EURUSD de 6 barras > 0 (dólar debilitándose) y correlación móvil de 60 observaciones de retornos oro-EURUSD > 0,2; salida con %B < 0,5 o correlación < 0; stop 2 ATR y objetivo 4 ATR.
- **Run:** `2515e12264ec`

### 42. `gold_ichimoku_cloud_trend_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Ichimoku 9/26/52: cierre sobre la nube Senkou causal (spans calculados 26 barras atrás), Tenkan-sen sobre Kijun-sen y volumen 3/24 >= 1,0 enganchan el estado largo hasta cierre bajo Kijun-sen; stop 2 ATR y objetivo 4 ATR.
- **Run:** `670f4aacdec9`

### 43. `gold_bollinger_rebound_reversion_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo, evento a 6 barras)
- **Descripción:** Rebote en la parte baja del canal de Bollinger: %B(20, 2σ) entre 0,1 y 0,35 con cambio de 1 barra > 0 y volumen 3/24 <= 1,2; evento largo fijo de 6 barras operadas no solapadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `29e649918f7d`

### 44. `gold_hma_trend_volume_4h`

- **Activo:** XAUUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 4h (solo largo)
- **Descripción:** Tendencia con Hull Moving Average de 24 barras operadas: cierre sobre la HMA, pendiente de 6 barras > 0 y volumen 3/24 >= 1,0 enganchan el estado largo hasta cierre bajo la HMA; stop 2 ATR y objetivo 4 ATR.
- **Run:** `113c1d411c19`

### 45. `btc_led_eth_residual_catchup_1h`

- **Activo:** ETHUSDT perpetuo (BTCUSDT solo como contexto, no se opera)
- **Temporalidad:** 1h
- **Descripción:** ETH se pone al día con BTC: movimiento de BTC de 3 barras de al menos 1,5 ATR de BTC, con volumen de BTC de 3 barras de al menos 1,3 veces el de las 24 anteriores, mientras el residuo de ETH frente a su beta de 168 barras (estimada antes del movimiento) va al menos 0,5 ATR de ETH en contra; se opera ETH en la dirección de BTC. Stop 2 ATR, objetivo 3 ATR y 12 barras como máximo.
- **Run:** `6c33606a0c35`

### 46. `eth_idiosyncratic_flow_continuation_1h`

- **Activo:** ETHUSDT perpetuo (BTCUSDT solo como contexto)
- **Temporalidad:** 1h
- **Descripción:** Continuación del movimiento propio de ETH: residuo de 6 barras frente a su beta con BTC de al menos 1 ATR de ETH, expansión de volumen de ETH (6 barras frente a 48) al menos 1,2 veces la de BTC y desequilibrio del flujo agresor de ETH de 6 barras del mismo signo; se opera en la dirección del residuo. Stop 2 ATR, objetivo 3 ATR y 12 barras como máximo.
- **Run:** `8576a6954c92`

### 47. `intraday_momentum_us_session_1h`

- **Activo:** ETHUSDT perpetuo
- **Temporalidad:** 1h, con la vela diaria UTC en formación como vista superior
- **Descripción:** Momentum intradía hacia la sesión de EE.UU.: al cierre de la barra de las 14:00 UTC, si el día UTC en curso subió (bajó) al menos 0,5 ATR diarios desde la apertura, cierra en el 30% extremo de su rango en esa dirección y su volumen acumulado es al menos el promedio de 20 días prorrateado a la hora, se sigue la dirección del día hasta las 24:00 UTC (10 barras). Una operación al día como máximo; stop 2 ATR y objetivo 3 ATR.
- **Run:** `71a4594edb8c`

### 48. `flow_absorption_daily_trend_1h`

- **Activo:** ETHUSDT perpetuo
- **Temporalidad:** 1h, con la tendencia de las velas diarias cerradas
- **Descripción:** Absorción del flujo agresor a favor de la tendencia diaria: con la pendiente de 5 días de la EMA(20) diaria de al menos 0,5 ATR diarios, desequilibrio del flujo agresor de 6 barras de al menos 0,05 en contra de la tendencia y precio que cede como máximo 0,5 ATR en esas 6 barras; se opera con la tendencia, contra el flujo. Stop 2 ATR, objetivo 3 ATR y 12 barras como máximo.
- **Run:** `526ee9635c3f`

### 49. `engulfing_volume_candle_exits_btc`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 5m, 15m y 1h (tres variantes de la misma regla)
- **Descripción:** Regla propuesta por el usuario. Al cierre de una vela de color contrario a la anterior, cuyo cuerpo envuelve el cuerpo anterior y con más volumen que la anterior, se opera en la dirección de la envolvente. En 15m y 1h, además, la envolvente alcista debe cerrar en el máximo de la vela anterior o por encima, y la bajista en su mínimo o por debajo; la variante de 5m no exigía esa condición. Stop a la distancia del cuerpo de la envolvente (su apertura), objetivo al doble (RR 1:2), sin break-even ni salida por tiempo, una posición a la vez.
- **Run:** sin `run_log` del motor; script `backtest_engulfing.py` en la carpeta del experimento.

### 50. `volume_divergence_small_candle_btc`

- **Activo:** BTCUSDT perpetuo
- **Temporalidad:** 5m, 15m y 1h (tres variantes de la misma regla)
- **Descripción:** Regla propuesta por el usuario: divergencia en volumen (esfuerzo sin resultado). Al cierre de una vela con cuerpo mayor que cero y de como mucho 0,25 ATR(14), y con volumen de al menos el doble del promedio de las 20 velas anteriores, se opera en contra de su color: venta tras una vela alcista, compra tras una bajista. Salidas del perfil: stop 2 ATR, objetivo 4 ATR y break-even cuando el precio avanza 2 ATR a favor; sin salida por tiempo, una posición a la vez.
- **Run:** sin `run_log` del motor; script `backtest_volume_divergence.py` en la carpeta del experimento.

### 51. `eurusd_pivot_rejection_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m) — primera estrategia de la ronda EURUSDc del 2026-12-16
- **Temporalidad:** 1h (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Rechazo del pivote clásico del día hábil anterior (P, S1, R1): acercamiento de 6 barras de al menos 1,0 ATR hacia S1 (o R1), perforación y cierre de vuelta dentro de la banda en la mitad del rechazo con volumen de 1 barra >= su media de 24; estado largo/corto hasta el pivote central P o 6 barras operadas como máximo; stop 2 ATR y objetivo 4 ATR.
- **Run:** `9595964e1fb2`

### 52. `eurusd_london_fix_reversal_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (largo/corto, decisión fija a las 15:00 UTC)
- **Descripción:** Reversión tras el movimiento previo al fix de Londres: desplazamiento acumulado de 3 barras de al menos 1,2 ATR que sigue en la última hora y volumen 3/24 >= 1,2; se opera el lado contrario durante 3 barras operadas fijas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `c8b5f62661a9`

### 53. `eurusd_asia_williams_reversion_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (largo/corto, sesión asiática 00:00-07:00 UTC)
- **Descripción:** Reversión en Asia con Williams %R(10) en extremo que gira (<= -80 y delta de 2 barras >= 5; espejo >= -20 y delta <= -5), con ATR(14) <= su media de 96 barras y volumen 3/24 <= 1,0; retención fija de 4 barras operadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `902bcf5cb9a1`

### 54. `eurusd_kama_efficiency_trend_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h con vista 4h cerrada (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Tendencia con Kaufman Adaptive Moving Average(10): cierre sobre la KAMA, pendiente de 3 barras > 0, efficiency ratio >= 0,25, cierre 4h cerrado sobre su EMA(20) con pendiente de 4 barras > 0 y volumen 3/24 >= 1,0 enganchan el estado; sale al cruzar KAMA o al girar pendiente o tendencia 4h; stop 2 ATR y objetivo 4 ATR.
- **Run:** `d78dd0988968`

### 55. `eurusd_vortex_trend_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h con vista 4h cerrada (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Cruce del Vortex Indicator(14): el spread VI+ - VI- cruza cero y se ensancha en 3 barras, con EMA(20) de 4h cerrada en el mismo sentido y pendiente de 4 barras positiva y volumen 3/24 >= 1,0; estado enganchado hasta cruce contrario o giro de la tendencia 4h; stop 2 ATR y objetivo 4 ATR.
- **Run:** `d2b826337f7c`

### 56. `eurusd_ultimate_oscillator_reversal_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Reversión por agotamiento del Ultimate Oscillator (7/14/28): UO de hace dos barras <= 35 y giro al alza >= 5 puntos (espejo >= 65 y caída >= 5) con volumen 3/24 >= 1,0; retención fija de 4 barras operadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `92282a293a2f`

### 57. `eurusd_gold_dollar_driver_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m) con XAUUSDc como contexto cross-asset (no operado)
- **Temporalidad:** 1h (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Continuación EURUSD tras un movimiento de oro de 4 barras >= 1,5 ATR (oro fuerte = dólar débil), con correlación de retornos EURUSD-oro de 120 barras >= 0,2, correlación de 24 barras >= la de 120 y volumen EURUSD 3/24 >= 0,8; retención fija de 4 barras no solapadas; stop 2 ATR y objetivo 4 ATR.
- **Run:** `a65155c5faeb`

### 58. `eurusd_trix_momentum_1h`

- **Activo:** EURUSDc (OTC CFD, Dukascopy 1m)
- **Temporalidad:** 1h con vista 4h cerrada (largo/corto, sesión 07:00-17:00 UTC)
- **Descripción:** Cruce de TRIX(15) sobre su línea de señal de 9 barras (espejo por debajo) con EMA(20) de 4h cerrada en el mismo sentido y pendiente de 4 barras favorable y volumen 3/24 >= 0,8; estado enganchado hasta cruce contrario o giro de la tendencia 4h; stop 2 ATR y objetivo 4 ATR.
- **Run:** `0d3b44f0e3df`

### 59. `orb_nasdaq_us_open_15m`

- **Activo:** USTECc (Nasdaq 100 CFD, Exness cuenta Cent, velas de 1 minuto exportadas de MT5) — primera estrategia de la ronda USTECc del 2026-12-17
- **Temporalidad:** 15m (largo/corto, sesión de contado de Nueva York)
- **Descripción:** Ruptura del rango de apertura (ORB): rango de la vela de 15m que abre a las 09:30 de Nueva York (sigue el horario de verano de EE.UU.); primer cierre de 15m por encima del máximo (o por debajo del mínimo) del rango entre las 10:00 y las 14:45, con volumen de ticks de la vela de apertura de al menos su media de 20 sesiones; una entrada al día, plano a las 15:45. Stop estructural en el extremo opuesto del rango de apertura más 0,25 ATR, objetivo 2R, break-even a 1R. La pidió el usuario en la sesión anterior y quedó pre-registrada sin correr; se adaptó al stop estructural antes de su primera corrida.
- **Run:** `b211504d70fd`

### 60. `gap_fade_thin_open_volume_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, una decisión al día a las 09:45 de Nueva York)
- **Descripción:** Desvanecer el gap de apertura: gap desde el último cierre de contado hasta la apertura de las 09:30 de entre 0,15 y 0,60 veces el rango medio de contado de 20 sesiones, vela de apertura de 15m en contra del gap y volumen de ticks de esa vela por debajo de su media de 20 sesiones; se opera hacia el cierre anterior desde las 09:45. Stop estructural en el extremo de la vela de apertura del lado del gap más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `bf578ca49e7f`

### 61. `double_bottom_top_volume_neckline_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Doble suelo y doble techo de Murphy dentro de la sesión: dos swings confirmados (2 velas a cada lado, conocidos solo al cerrar la segunda vela posterior) separados al menos 4 velas, a menos de 0,5 ATR entre sí, con línea de cuello a al menos 1,5 ATR y menos volumen de ticks en el segundo extremo; entrada en el primer cierre más allá de la línea de cuello con volumen por encima de la media del patrón, decisiones de 09:35 a 14:45, una al día. Stop estructural en el extremo del patrón más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Se pasó de 15m a 5m antes de correr (en 15m daba 29 entradas en 7 años).
- **Run:** `bbf8bb91ea43`

### 62. `rsi_divergence_swing_volume_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Divergencia del RSI de Wilder(14), calculado sobre los cierres de contado: el segundo de dos swings confirmados de la sesión hace un nuevo extremo de precio con un RSI al menos 3 puntos mejor y menos volumen de ticks que el primero; entrada cuando la vela que confirma el swing cierra más allá del extremo opuesto de la vela del swing, decisiones de 09:35 a 14:45, una al día. Stop estructural en el extremo del segundo swing más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `d0629f63852d`

### 63. `gap_and_go_open_volume_confirmation_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, una decisión al día a las 09:45 de Nueva York)
- **Descripción:** Seguir el gap confirmado: gap de al menos 0,20 veces el rango medio de contado de 20 sesiones, vela de apertura de 15m que extiende el gap y volumen de ticks de esa vela de al menos su media de 20 sesiones; se opera a favor del gap desde las 09:45. Stop estructural en el extremo de la vela de apertura opuesto al gap más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Lectura contraria a la 60 sobre otro conjunto de días.
- **Run:** `f2dba12bfa3e`

### 64. `session_vwap_trend_pullback_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Retroceso al VWAP de sesión (anclado a las 09:30, ponderado por ticks) en días de tendencia: VWAP que sube al menos 0,2 ATR en la última hora, proporción neta de cierres de la sesión por encima de al menos 0,3, un toque del VWAP en las últimas 3 velas y una vela que cierra sobre el VWAP y sobre el máximo anterior con más volumen que la media de las 3 anteriores; decisiones de 10:45 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo (máximo) de las últimas 3 velas más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `1d756ab864e7`

### 65. `ema_cross_trend_volume_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, medias sobre las velas de contado de las sesiones)
- **Descripción:** Cruce de la EMA de 9 sobre la de 21 velas de contado en el sentido de la pendiente de 4 velas de la EMA de 80 (unas tres sesiones), con volumen de ticks de la vela del cruce por encima de la media de las 20 velas de contado anteriores; decisiones de 10:00 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo (máximo) de las últimas 5 velas de contado de la sesión más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `1716c02511ff`

### 66. `prior_close_strength_continuation_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, una decisión al día a las 09:45 de Nueva York)
- **Descripción:** Continuación del cierre fuerte: la sesión regular anterior cerró en el 20% superior (inferior) de su rango de contado con volumen de ticks de contado de al menos su media de 20 sesiones, y la vela de apertura de hoy cierra por encima (debajo) del último cierre de contado; se opera en ese sentido desde las 09:45. Stop estructural en el menor (mayor) entre el mínimo (máximo) de la vela de apertura y el cierre anterior, más 0,25 ATR; objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `c5de76d0e9ee`

### 67. `prior_day_sweep_choch_5m`

- **Activo:** USTECc (Nasdaq 100 CFD) — primera estrategia de la ronda Smart Money Concepts del 2026-12-17
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Barrido de la liquidez del día anterior con cambio de carácter (CHoCH): la sesión de contado opera por debajo del mínimo (por encima del máximo) de la sesión regular anterior y luego una vela de 5m cierra de vuelta dentro del rango anterior y por encima del último swing alto confirmado anterior al mínimo de la sesión (el último máximo descendente), con volumen de ticks por encima de la media de las 20 velas de contado previas; decisiones de 09:45 a 14:45, una al día; espejo para cortos. Stop estructural en el extremo de la sesión (el barrido) más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Primera estrategia de la ronda SMC.
- **Run:** `dfe4d30b47c3`

### 68. `bos_fvg_retrace_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, estructura sobre las velas de contado de las sesiones)
- **Descripción:** Ruptura de estructura (BOS: primer cierre de contado por encima del último swing alto confirmado) en una vela de desplazamiento que deja un fair value gap de tres velas (mínimo de la tercera por encima del máximo de la primera), con volumen de ticks de la vela central por encima de su media de 20 velas; entrada en el primer retroceso al gap (dentro de 12 velas de la misma sesión) que cierra sin llenarlo; decisiones de 10:00 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo de la vela que lanzó el desplazamiento más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `26ebac6b531b`

### 69. `bos_order_block_retest_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, estructura sobre las velas de contado de las sesiones)
- **Descripción:** Retest del order block: tras un BOS con volumen de ticks por encima de su media de 20 velas, el bloque es la última vela bajista de la sesión entre las 8 anteriores a la ruptura; entrada en el primer retorno al bloque (dentro de 16 velas) que cierra por encima de su mínimo; decisiones de 10:00 a 14:45, una al día; espejo para cortos. Stop estructural en el mínimo del bloque más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `08a319c70f24`

### 70. `equal_lows_highs_sweep_reversal_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Barrido de mínimos (máximos) iguales: los dos últimos swings bajos confirmados de la sesión, separados al menos 4 velas, a menos de 0,15 ATR entre sí y sin nada más bajo entre ellos, forman un pool de liquidez; una vela que opera por debajo y un cierre de vuelta por encima en 3 velas, con volumen del barrido por encima de su media de 20 velas, dan la entrada; decisiones de 09:45 a 14:45, una al día; espejo para cortos. Stop estructural en el extremo del barrido más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Es la operación opuesta a la 61 (ruptura del doble suelo por la línea de cuello).
- **Run:** `e9e615eadfab`

### 71. `htf_bias_discount_choch_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m con estructura de 1h (largo/corto)
- **Descripción:** Entrada de arriba abajo: sesgo de 1h por estructura (alcista tras un cierre de 1h por encima del último swing alto confirmado, hasta que se pierde el swing bajo protegido que lo produjo), cierre de 5m en la mitad inferior (discount) del rango de 1h y un CHoCH de 5m (primer cierre sobre el último swing alto confirmado de la sesión) con volumen de ticks por encima de su media de 20 velas; decisiones de 09:45 a 14:45, una al día; espejo en premium con sesgo bajista. Stop estructural en el mínimo del retroceso de 5m del que sale el CHoCH más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45. Se pasó de 15m a 5m antes de correr (10 entradas en 15m).
- **Run:** `3e26038e85f9`

### 72. `inverse_fvg_reclaim_15m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 15m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Fair value gap invertido: un gap bajista de tres velas con volumen de la vela central por encima de su media de 20 velas y, dentro de 16 velas de la misma sesión, un cierre por encima del techo del gap con volumen por encima de su media (el desequilibrio vendedor falló y el gap pasa a soporte); decisiones de 10:00 a 14:45, una al día; espejo para cortos con gaps alcistas. Stop estructural en el mínimo del movimiento fallido (desde la primera vela del gap hasta la entrada) más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `af2b60cd70ad`

### 73. `judas_swing_midnight_open_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, primera hora y media de la sesión de contado)
- **Descripción:** Power of three con Judas swing: la sesión de contado opera por debajo del mínimo nocturno (00:00 a 09:30 de Nueva York) y luego una vela de 5m cruza de vuelta por encima de la apertura de medianoche con volumen de ticks por encima de su media de 20 velas; decisiones de 09:40 a 11:00, una al día; espejo para cortos sobre el máximo nocturno. Stop estructural en el extremo de la sesión más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `1d7881b592f9`

### 74. `silver_bullet_fvg_5m`

- **Activo:** USTECc (Nasdaq 100 CFD)
- **Temporalidad:** 5m (largo/corto, ventana de 10:00 a 11:30 de Nueva York)
- **Descripción:** ICT Silver Bullet: el primer fair value gap de tres velas de 5m formado entre las 10:00 y las 11:00 con volumen de la vela central por encima de su media de 20 velas; entrada en el primer retroceso al gap que cierra sin llenarlo, hasta la vela que abre a las 11:25; un setup al día. Stop estructural en el extremo de la vela que lanzó el desplazamiento más 0,25 ATR, objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `f6124a924027`

### 75. `smt_divergence_sweep_reclaim_5m`

- **Activo:** USTECc (Nasdaq 100 CFD), con US500c (S&P 500 CFD, mismo bróker) solo como contexto
- **Temporalidad:** 5m (largo/corto, velas de contado de la sesión en curso)
- **Descripción:** Divergencia SMT (Smart Money Technique): USTECc opera por debajo de su último swing bajo confirmado de la sesión mientras US500c, en las mismas velas, se mantiene por encima de su propio mínimo de ese swing (el mínimo de US500c en las 5 velas alrededor del pivote): el Nasdaq barrió los stops y el S&P 500 no confirmó el nuevo mínimo. Entrada en el cierre de vuelta por encima del swing dentro de 3 velas, con el volumen de ticks del barrido por encima de su media de 20 velas; decisiones de 09:45 a 14:45, una al día; espejo para cortos. Stop estructural en el extremo del barrido más 0,25 ATR (mediana 0,93 ATR de 5m), objetivo 2R, break-even a 1R, plano a las 15:45.
- **Run:** `33493f2cfd9c`

## 3. Conclusiones

### 3.1 Veredicto

Ninguna de las 28 estrategias cumple los siete criterios de rentabilidad. Tres quedaron **inconclusas** con neto positivo y 6 de 7 criterios (la 20, la 23 y la 25); las tres fallan solo el Deflated Sharpe. La 1 también figura como inconclusa, pero no generó trades suficientes para evaluarse. Las demás con neto positivo fueron rechazadas.

La ronda LINKUSDT 2026-12-15 (estrategias 29 a 36) tampoco añadió ninguna rentable: ninguna cumple los siete criterios. La 32 es la única con neto positivo (+2,03%) y queda **inconclusa**, con 4 de 7 criterios; la 29 y la 31 son inconclusas por muestra (<100 trades) pese a neto negativo; las demás fueron rechazadas.

La ronda de oro XAUUSDc 2026-12-15/16 (estrategias 37 a 44, 8 estrategias, 900 días de validación) tampoco añadió ninguna rentable: las 37 y 38 perdieron antes de costos y quedan **rechazadas**; las 39 a 44 tienen neto positivo pero quedan **inconclusas** porque ninguna cumple los siete criterios. La 44 (`gold_hma_trend_volume_4h`) pasa 6 de 7 y falla solo el Deflated Sharpe (0,940 con 8 trials frente a 0,95); la 40 (`gold_rolling_vwap_trend_4h`) pasa 5 de 7 y falla DSR (0,881) y el control aleatorio (88%); la 43 (`gold_bollinger_rebound_reversion_4h`) pasa 5 de 7 y falla DSR (0,085) y aleatorio (84%); las 39, 41 y 42 pasan 4 de 7.

La ronda de ETHUSDT 2026-12-16 (estrategias 45 a 48, 4 estrategias, 900 días de validación) tampoco añadió ninguna rentable. La 47 (`intraday_momentum_us_session_1h`) pasa 6 de 7 y falla solo el Deflated Sharpe (0,797 con 3 trials sobre ETHUSDT frente a 0,95); queda **inconclusa**. La 45 tiene neto positivo pero falla ventanas positivas, aleatorio y DSR, y queda **rechazada**; la 46 y la 48 pierden antes de costos y quedan **rechazadas**.

La estrategia 49 (vela envolvente con volumen sobre BTCUSDT, propuesta por el usuario) queda **rechazada** en sus tres temporalidades: pierde -40,20% en 5m, -5,44% en 15m y -15,41% en 1h.

La estrategia 50 (divergencia en volumen sobre BTCUSDT, propuesta por el usuario) queda **rechazada** en sus tres temporalidades. En 5m gana +2,46%, pero falla ventanas positivas (16/30), margen de costos (break-even ~1,2 bps, se exigen 2) y Deflated Sharpe. En 15m y 1h pierde -7,20% y -6,84%, ya antes de costos.

La ronda EURUSDc 2026-12-16 (estrategias 51 a 58, 8 estrategias de 1h, 900 días de validación) tampoco añadió ninguna rentable ni ninguna con neto positivo: las ocho quedan **rechazadas** (las ocho superan 100 trades y pierden tras costos). La mejor en neto es la 53 (`eurusd_asia_williams_reversion_1h`, -0,16%, 13/30 ventanas positivas, break-even 0,24 bps = 0,49x) y la 58 (`eurusd_trix_momentum_1h`, -0,29%, 13/30, break-even 0,15 bps = 0,31x); ambas ganan en bruto (+0,32 y +0,24 USD) pero los costos se comen el margen. La 55 (`eurusd_vortex_trend_1h`) tiene el mejor IC del run (+0,051, t 3,28, p 0,001) con bruto casi nulo (+0,09 USD) y neto -0,42%; la 54 (`eurusd_kama_efficiency_trend_1h`) hizo 621 trades con bruto +0,24 USD y neto -1,24%; las 51, 52, 56 y 57 perdieron antes de costos (la 57 usa XAUUSDc como contexto).

La ronda USTECc 2026-12-17 (estrategias 59 a 66, 8 estrategias intradía de 15m y 5m sobre el Nasdaq 100 CFD, 1800 días de validación, primera ronda con stop estructural y objetivo a 2R) tampoco añadió ninguna rentable. La 65 (`ema_cross_trend_volume_15m`) es la única **inconclusa**: +2,91% neto (+0,58% anual), 175 trades, break-even de 3,66 bps (7,3x) y supera al 99% de los sorteos aleatorios, pero solo 26 de 60 ventanas son positivas y su Deflated Sharpe es 0,510. La 59 (ORB, +1,80%) y la 63 (gap-and-go, +1,02%) tienen neto positivo pero no superan al control aleatorio al 95% y quedan **rechazadas**. Las otras cinco (60, 61, 62, 64 y 66) pierden ya antes de costos o, en la 62, quedan en cero bruto, y quedan **rechazadas**.

La ronda Smart Money Concepts sobre USTECc 2026-12-17 (estrategias 67 a 74, 8 estrategias intradía de 5m y 15m, las mismas 1800 días de validación y el mismo stop estructural) tampoco añadió ninguna rentable. La 68 (`bos_fvg_retrace_15m`) es la única **inconclusa**: +3,36% neto (+0,67% anual), 284 trades, break-even de 2,78 bps (5,6x) y supera al 99% de los sorteos aleatorios, pero solo 32 de 60 ventanas son positivas y su Deflated Sharpe es 0,431 con 10 trials. La 69 (order block, +0,95%), la 71 (sesgo de 1h con CHoCH, +0,27%), la 73 (Judas swing, +1,23%) y la 74 (Silver Bullet, +1,05%) tienen neto positivo pero no superan al control aleatorio al 95% y quedan **rechazadas**. La 67 (barrido del día anterior), la 70 (mínimos iguales) y la 72 (FVG invertido) pierden ya antes de costos y quedan peor que el 96% de los sorteos aleatorios.

La estrategia 75 (`smt_divergence_sweep_reclaim_5m`, divergencia SMT entre USTECc y US500c, pedida por el usuario después de la ronda) queda **rechazada**: 513 trades, -1,89% neto (-0,39% anual), -0,55% ya sin costos, 22/60 ventanas positivas, hit rate 27,3% y supera solo al 16% de los sorteos aleatorios.

### 3.2 Mejores estrategias encontradas

| # | Estrategia | TF | Neto | Rentabilidad anual | Estado | Qué dicen las pruebas |
|---|---|---|---|---|---|---|
| 25 | `garch_calm_shock_continuation_1h` | 1h | +6,70% | +2,66% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 162 trades, 18/30 ventanas positivas (el mínimo), break-even de 8,91 bps (el segundo mayor del workspace), supera al 96% de los sorteos, Sharpe de 0,89 y IC del ridge significativo (+0,051, t 3,25). Ambas mitades de la muestra son positivas (+3,79% y +2,81%). |
| 23 | `failed_breakout_spring_upthrust_1h` | 1h | +9,94% | +3,92% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 432 trades, 18/30 ventanas positivas (el mínimo), break-even de 5,46 bps, supera al 98% de los sorteos, Sharpe de 0,88. IC del ridge nulo (+0,009, t 0,46). Ambas mitades positivas (+7,78% y +2,00%), con la ganancia concentrada en las primeras 20 ventanas. |
| 20 | `marubozu_volume_continuation_1h_3y` | 1h | +11,67% | +4,58% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe. 602 trades, 18/30 ventanas positivas, supera al 99% de los sorteos, Sharpe de 0,88. Toda la ganancia viene de las primeras 20 ventanas (+11,93%); las últimas 10 quedan planas (-0,22%). |
| 32 | `stochastic_daily_momentum_sync_4h` | 4h | +2,03% | +3,55% | **inconclusa** | Pasa 4 de 7: neto positivo, 110 trades (>=100), 4/6 ventanas positivas y drawdown 2,12% (<15%). Falla el múltiplo de costo (break-even 10,13 bps = 1,7x, se exige 2x), el Deflated Sharpe (0,026 con 28 trials) y el control aleatorio (85%, se exige 95%). IC del ridge +0,142 (t 2,94). |
| 44 | `gold_hma_trend_volume_4h` | 4h | +8,06% | +3,19% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe (0,940 con 8 trials, umbral 0,95). 214 trades, 22/30 ventanas positivas (73%), break-even de 10,41 bps (10,4x), percentil aleatorio 98%, drawdown 0,85%, Sharpe 1,53 y el mejor IC del run (+0,074, t 2,30, p 0,023). La longitud HMA24 se seleccionó en entrenamiento (no contada en el DSR: 0,940 es optimista). Candidata fuerte, no rentable. |
| 40 | `gold_rolling_vwap_trend_4h` | 4h | +10,86% | +4,27% | **inconclusa** | Pasa 5 de 7: neto, 246 trades, 19/30 ventanas (63%), break-even 12,30 bps (12,3x), drawdown 1,10%. Falla DSR (0,881 con 4 trials) y aleatorio (88% vs 95%). Sharpe 1,38, payoff 1,84, IC +0,038 (t 0,93). |
| 43 | `gold_bollinger_rebound_reversion_4h` | 4h | +2,37% | +0,96% | **inconclusa** | Pasa 5 de 7: neto, 166 trades, 18/30 ventanas (60%, el mínimo), break-even 4,49 bps (4,5x), drawdown 1,95%. Falla DSR (0,085 con 7 trials) y aleatorio (84%). IC nulo (+0,000, t 0,01); screening de entrenamiento divulgado y no contado en el DSR. |
| 39 | `gold_keltner_breakout_trend_4h` | 4h | +5,99% | +2,39% | **inconclusa** | Pasa 4 de 7: neto, 163 trades, break-even 10,31 bps (10,3x), drawdown 0,88%. Falla ventanas positivas (17/30, 57%), DSR (0,862 con 3 trials) y aleatorio (74%). Sharpe 1,12, IC +0,022 (t 0,72). |
| 41 | `gold_bollinger_dollar_driver_4h` | 4h | +4,07% | +1,63% | **inconclusa** | Pasa 4 de 7: neto, 157 trades, break-even 8,45 bps (8,5x), drawdown 0,99%. Falla ventanas positivas (15/30), DSR (0,310 con 5 trials) y aleatorio (55%). Con EURUSDc de contexto; Sharpe 0,75, IC +0,024 (t 0,65). |
| 42 | `gold_ichimoku_cloud_trend_4h` | 4h | +7,64% | +3,03% | **inconclusa** | Pasa 4 de 7: neto, 237 trades, break-even 10,10 bps (10,1x), drawdown 1,22%. Falla ventanas positivas (16/30), DSR (0,659 con 6 trials) y aleatorio (52%). Sharpe 1,09, IC +0,069 (t 1,93, p 0,055). |
| 47 | `intraday_momentum_us_session_1h` (ETHUSDT) | 1h | +10,22% | +4,03% | **inconclusa** | Pasa 6 de 7; solo falla el Deflated Sharpe (0,797 con 3 trials sobre ETHUSDT; cerca de cero si se cuentan las 28 pruebas sobre BTC en los mismos días). 111 trades (justo sobre el mínimo), 18/30 ventanas positivas (el mínimo), break-even de 18,95 bps (19x, el mayor de todas), supera al 99% de los sorteos, Sharpe 1,10, drawdown 2,36%. Ambas mitades positivas (+5,77% y +4,22%); ganan largos y cortos. La dirección invertida sobre los mismos disparos da -9,07% y supera al 98% de días al azar a las 14:00. IC del ridge en todas las horas nulo (-0,021, t -0,78). |
| 65 | `ema_cross_trend_volume_15m` (USTECc) | 15m | +2,91% | +0,58% | **inconclusa** | Pasa 5 de 7: neto, 175 trades, break-even 3,66 bps (7,3x), drawdown 0,81% y supera al 99% de los sorteos aleatorios. Falla ventanas positivas (26/60, 43%) y el Deflated Sharpe (0,510 con 7 trials sobre USTECc). Las 5 mejores ventanas suman +3,64%, más que el total; ambas mitades positivas (+1,83% y +1,06%). IC del ridge nulo (-0,001, t -0,06). Primera candidata con stop estructural y objetivo 2R; con un 25% de tope de concentración rinde poco en términos absolutos. |
| 68 | `bos_fvg_retrace_15m` (USTECc) | 15m | +3,36% | +0,67% | **inconclusa** | Pasa 5 de 7: neto, 284 trades, break-even 2,78 bps (5,6x), drawdown 0,71% y supera al 99% de los sorteos aleatorios. Falla ventanas positivas (32/60, 53%) y el Deflated Sharpe (0,431 con 10 trials sobre USTECc). Las 5 mejores ventanas suman +3,80%, más que el total; ambas mitades positivas (+1,92% y +1,38%). El ridge no entrenó (fold 21 con 39 filas). t por ventanas ≈ 1,3, por debajo del ~1,8 que alcanza la mejor de 16 estrategias de ruido. Mejor neto de las 16 pruebas sobre USTECc. |

Otras estrategias con neto positivo, todas **rechazadas**:

| # | Estrategia | Neto | Rentabilidad anual | Por qué no sirve |
|---|---|---|---|---|
| 45 | `btc_led_eth_residual_catchup_1h` (ETHUSDT) | +4,20% | +1,68% | 17/30 ventanas positivas (57%), supera solo al 64% de los sorteos, IC nulo y break-even de 2,75 bps; las últimas 10 ventanas quedan planas (+0,19%). |
| 28 | `hmm_stress_onset_continuation_1h` | +3,38% | +1,36% | Falla el aleatorio (94%, se exige 95%) y el Deflated Sharpe; las últimas 10 ventanas pierden (-3,68%). Es la comprobación de robustez de la 25 y sale más débil. |
| 27 | `kalman_gap_calm_reversion_1h` | +6,48% | +2,58% | Mayor margen de costos del workspace (10,86 bps), pero solo 15/30 ventanas positivas, supera al 92% de los sorteos y 128 trades; las últimas 10 ventanas quedan planas (+0,28%). |
| 19 | `flow_persistence_4h_3y` | +9,58% | +3,78% | Neto positivo con break-even de 4,76 bps, pero 16/30 ventanas positivas (53%, se exige 60%), supera solo al 87% de los sorteos, DSR de 0,067 e IC del ridge nulo. |
| 14 | `tsmom_volume_confirmed_4h` | +1,91% | +2,33% | El re-test de ~3 años (18) dio -11,39%; el resultado con 10 ventanas fue azar. |
| 22 | `ticket_size_flow_continuation_1h` | +3,20% | +1,28% | IC nulo (+0,014, t 0,79) y supera solo al 80% de los sorteos: no se distingue de la mecánica de las barreras. |
| 16 | `kalman_trend_initiation_volume_1h` | +1,30% | +1,58% | El re-test de ~3 años (17) dio +0,07%, con -1,20% en las 20 ventanas inéditas y break-even de 1,07 bps. |
| 13 | `flow_persistence_4h` | +1,06% | +1,29% | Es la versión de 10 ventanas de la 19, con la misma regla; supera solo al 68% de los sorteos. |
| 3 | `squeeze_breakout_volume_expansion_15m` | +0,42% | +1,28% | Break-even de 1,8x, menor que el 2x exigido, con solo 4 ventanas. |
| 17 | `kalman_trend_initiation_volume_1h_3y` | +0,07% | +0,03% | Neto prácticamente nulo y supera al 48% de los sorteos. |
| 59 | `orb_nasdaq_us_open_15m` (USTECc) | +1,80% | +0,36% | Supera solo al 83% de los sorteos, 32/60 ventanas positivas (53%), break-even de 1,04 bps (2,1x, justo sobre el mínimo), DSR 0,647 e IC del ridge negativo (-0,040, t -1,71). |
| 63 | `gap_and_go_open_volume_confirmation_15m` (USTECc) | +1,02% | +0,21% | Break-even de 1,83 bps (3,7x), pero supera solo al 87% de los sorteos, 28/60 ventanas positivas y DSR 0,353. |
| 73 | `judas_swing_midnight_open_5m` (USTECc) | +1,23% | +0,25% | Supera solo al 91% de los sorteos, 29/60 ventanas positivas, break-even 1,25 bps (2,5x), DSR 0,000 e IC del ridge significativamente negativo (-0,055, t -3,38); las últimas 30 ventanas quedan planas (-0,08%). |
| 74 | `silver_bullet_fvg_5m` (USTECc) | +1,05% | +0,21% | Break-even 0,92 bps (1,8x, bajo el 2x), supera al 93% de los sorteos, 26/60 ventanas, hit rate 32,8% y DSR 0,000. |
| 69 | `bos_order_block_retest_15m` (USTECc) | +0,95% | +0,19% | Supera solo al 88% de los sorteos, 27/60 ventanas, DSR 0,047; las primeras 30 ventanas ganan +2,09% y las últimas pierden -1,16%. |
| 71 | `htf_bias_discount_choch_5m` (USTECc) | +0,27% | +0,05% | Neto casi nulo, break-even 0,89 bps (1,8x), supera al 80% de los sorteos, 22/60 ventanas; 144 de 193 entradas son cortos. |

La ronda EURUSDc 2026-12-16 (51 a 58) no añadió ninguna estrategia con neto positivo: las cuatro con bruto positivo (53, 54, 55 y 58) fueron **rechazadas** porque los costos las dejaron en neto negativo, y las otras cuatro (51, 52, 56 y 57) perdieron antes de costos.

### 3.3 Lectura de las mejores candidatas

Ninguna de las tres inconclusas demuestra un edge operable (detalle de la 20 en el [Anexo B](#anexo-b-la-candidata-más-fuerte-marubozu_volume_continuation_1h_3y) y de la 23 y la 25 en el [Anexo B2](#anexo-b2-revisión-independiente-de-las-candidatas-23-y-25)):

- **Rentabilidad modesta.** Entre +2,7% y +4,6% anual con un riesgo del 1% por operación y el tope de concentración del 25%, que reduce el riesgo efectivo a una fracción de ese 1%.
- **Costos.** La 25 es la que más margen tiene: gana unos 18 a 24 bps brutos por ida y vuelta y sigue positiva con un half spread de 5 bps (+2,96%); se anula con 10 bps (-0,74%). La 23 y la 20 ganan unos 9 a 11 bps brutos y se anulan con un half spread de 5 bps. El spread real del instrumento en el broker no se ha medido, y se aplica en la barra siguiente a un evento de volumen alto, cuando los spreads son más anchos.
- **Muestra.** El Sharpe de ~0,9 en ~2,5 años tiene un error estándar de ~0,6: con ningún número de trials llega a un Deflated Sharpe de 0,95. 18 de 30 ventanas positivas no se distingue de una moneda (p binomial ≈ 0,18) y las tres están justo en el mínimo del 60%.
- **Búsqueda.** El motor cuenta 28 trials sobre las mismas 900 días de validación; la búsqueda real es mayor. Un estadístico t por operación de ~1,6 a 1,7 es lo que alcanza la mejor de ~27 estrategias de puro ruido.

**Candidata 32 (LINKUSDT, ronda 29 a 36).** Es la única de las ocho con neto positivo: +2,03% en 210 días (+3,55% anualizado), 110 trades, 4/6 ventanas positivas, payoff 1,88 y drawdown máximo 2,12%. Supera al 85% de los sorteos aleatorios con las mismas salidas y tiene IC del ridge +0,142 (t 2,94), pero no es rentable: su break-even es 10,13 bps (1,7x el costo asumido de 6 bps, por debajo del 2x exigido), el Deflated Sharpe es 0,026 con 28 trials y el percentil aleatorio no llega al 95%. Además su ganancia está concentrada en la primera ventana (+2,07% de los +2,03% totales; las otras cinco suman ≈0,00%), con una expectativa de +0,018% del capital por trade; a 2x el costo asumido el neto sería de unos -0,9%. Ver [Anexo B3](#anexo-b3-revisión-independiente-de-la-candidata-32).

**Ronda de oro XAUUSDc (estrategias 37 a 44, 900 días).** Ninguna de las seis inconclusas de oro demuestra aún un edge operable; la 44 es la candidata más fuerte del run completo y la 40 la segunda:

- **La 44 (HMA24)** gana +8,06% neto (+3,19% anualizado) con 214 trades, 22/30 ventanas positivas (73%), payoff 1,83, Sharpe 1,53, drawdown 0,85%, break-even 10,41 bps (10,4x), percentil aleatorio 98% e IC del ridge +0,074 (t 2,30, p 0,023). Falla solo el Deflated Sharpe: 0,940 con 8 trials, a 0,010 del umbral. Además la longitud HMA24 se eligió mirando dos tramos de entrenamiento (2020-01 a 2024-03), búsqueda que el motor no cuenta en el DSR; el 0,940 ya es optimista y no autoriza a llamarla rentable.
- **La 40 (VWAP móvil 40)** gana +10,86% neto (+4,27% anualizado), 246 trades, 19/30 ventanas positivas, payoff 1,84, Sharpe 1,38, drawdown 1,10%, break-even 12,30 bps (12,3x) e IC +0,038 (t 0,93); falla DSR (0,881 con 4 trials) y control aleatorio (88%).
- **Costos y muestra:** en oro el costo asumido (1 bps por lado, medio spread estimado) es diminuto frente al bruto: las seis positivas sobreviven entre 4,5x y 12,3x el costo. El límite no es el spread sino el Deflated Sharpe a 8 trials y, en varias, el control aleatorio y las ventanas positivas. Con Sharpe ~1,5 en 2,5 años, el error estándar ronda 0,6; el holdout sellado [2026-09-01, 2026-12-15) no se leyó.
- **Volumen y datos (oro):** todo el run de oro usa el proxy `volume_ticks` de Dukascopy (actividad del feed OTC, no volumen real negociado), autorizado por el usuario; los resultados pueden estar distorsionados por ese proxy. Los swaps diarios no se modelan y quedan excluidos; la 41 usó EURUSDc solo como contexto (no operado ni simulado).

**Ronda de ETHUSDT (estrategias 45 a 48, 900 días).** La 47 es la única candidata, sin llegar a demostrar un edge (detalle en el [Anexo B5](#anexo-b5-revisión-independiente-de-la-candidata-47)):

- **Lo que la distingue.** Tiene el mayor margen de costos de todo el documento (break-even de 18,95 bps; gana unos 42 bps brutos por ida y vuelta, y con un half spread de 5 bps sigue en +7,77%). Es la primera cuya dirección queda confirmada por un control: los mismos disparos con la dirección invertida pierden -9,07%. Además supera al 98% de los sorteos de días al azar a la misma hora, así que no es un efecto de la hora del día. Ambas mitades de la muestra son positivas y ganan largos (+526 USD, 50 trades) y cortos (+466 USD, 61 trades).
- **Lo que le falta.** 111 trades en 900 días (unos 3,7 por ventana), 18 de 30 ventanas positivas (justo el mínimo) y un t por operación de 1,7 a 2,0; 2024 perdió (-209 USD) y 2025 y 2026 ganaron. El Deflated Sharpe de 0,797 cuenta solo 3 trials sobre ETHUSDT. La idea se eligió después de 28 pruebas sobre BTCUSDT en los mismos días, y con ~31 trials la mejor estrategia de ruido alcanza un t y un Sharpe de este tamaño. El IC del ridge sobre todas las horas es nulo y no prueba la hipótesis condicional de las 14:00.
- **Rentabilidad modesta.** +4,03% anual con posiciones pequeñas: el tope de concentración del 25% deja un riesgo efectivo de ~0,36% por operación.

**Ronda EURUSDc (estrategias 51 a 58, 900 días, 1h).** Ninguna de las ocho es rentable ni siquiera queda con neto positivo; las ocho superan 100 trades y se rechazan por neto negativo. Las más cercanas en bruto:

- **La 53 (Williams %R en Asia)** gana +0,32 USD bruto con 136 trades y hit rate 48,5%, pero el costo de ida y vuelta (0,68 USD) la deja en -0,16% neto (-0,06% anualizado). Break-even 0,24 bps por lado (0,49x el asumido de 0,5 bps); payoff 0,91; 13/30 ventanas positivas; percentil aleatorio 67%; DSR 0,016 con 3 trials. El IC del ridge es +0,037 (t 2,00, p 0,046).
- **La 58 (cruce TRIX)** gana +0,24 USD bruto con 180 trades y hit rate 49,4%, pero el costo (0,88 USD) la deja en -0,29% neto (-0,12% anualizado). Break-even 0,15 bps (0,31x); payoff 0,93; 13/30 ventanas positivas; aleatorio 42%; DSR 0,000 con 8 trials. IC +0,010 (t 0,63).
- **La 55 (Vortex 14 con EMA 4h)** tiene el mejor IC del run (+0,051, t 3,28, p 0,001) y 56% de períodos positivos, pero el cruce enganchado solo gana +0,09 USD bruto con 210 trades (hit 41,9%) y pierde 0,42% neto; break-even 0; 10/30 ventanas; aleatorio 38%; DSR 0,004.
- **La 54 (KAMA con efficiency ratio)** es la que más operó (621 trades, hit 38,2%) con bruto +0,24 USD y neto -1,24% (costos 3,03 USD); break-even 0,03 bps (0,06x); 10/30 ventanas; aleatorio 35%; IC +0,020 (t 1,23).
- **Las otras cuatro perdieron antes de costos:** 51 (rechazo de pivotes, -0,59%, 188 trades, IC +0,039 t 2,34), 52 (reversión del fix 15:00 UTC, -1,34%, 222 trades), 56 (Ultimate Oscillator, -1,88%, 232 trades) y 57 (conducción oro→dólar con XAUUSDc de contexto, -1,50%, 328 trades). La 51 es el caso más claro de IC positivo y significativo con bruto negativo (-0,38 USD).
- **Costos y muestra:** el costo asumido de 0,5 bps por lado (~1,8x el spread vivo de 6 puntos=0,56 bps leído en MT5) es razonable y aun así mata los brutos pequeños de las reglas 1h: el break-even de las únicas con margen (53 y 58) es 0,15-0,24 bps, lejísimos del 2x exigido. El tope de concentración del 25% sobre 224,85 USD y el lote mínimo de 0,01 (1000 EUR/lote) hicieron que ninguna señal se omitiera por lote mínimo; el riesgo efectivo por operación quedó por debajo del 1% nominal. El holdout sellado [2026-09-01, 2026-12-15) no se leyó.

**Ronda USTECc: la 65** (`ema_cross_trend_volume_15m`, detalle en el [Anexo B6](#anexo-b6-revisión-independiente-de-la-candidata-65)):

- **Rentabilidad mínima.** +2,91% en 1800 días (+0,58% anual) con el tope de concentración del 25%: cada operación arriesga ~0,15% del capital, no el 1%.
- **Costos holgados, señal no demostrada.** El break-even de 3,66 bps (7,3x) dice que los costos no borrarían el bruto si fuera real, no que lo sea: con ~3 operaciones al mes y stops de ~0,6% del precio el costo pesa poco por diseño.
- **Suerte y régimen.** t ≈ 1,2 sobre las ventanas; tres meses de caídas (2022-02, 2022-08, 2025-04) explican el 85% del neto; sin las cuatro mejores ventanas es negativo. El percentil aleatorio de 99% está inflado por un control que rota la señal a cualquier hora del día (~91% frente a su propia dispersión) y es el mejor de 8. El DSR, en una sola frecuencia, queda por debajo de 0,5.
- **Salidas.** El objetivo de 2R casi no se alcanza antes de las 15:45 (pago 1,08); el resultado depende de la dirección hasta el cierre, no de la relación 1:2.

**Ronda Smart Money Concepts sobre USTECc: la 68** (`bos_fvg_retrace_15m`, detalle en el [Anexo B7](#anexo-b7-revisión-independiente-de-la-candidata-68)):

- **Rentabilidad mínima.** +3,36% en 1800 días (+0,67% anual) con el tope de concentración del 25%; el riesgo efectivo por operación es una fracción del 1% nominal.
- **Lo que la favorece.** Es el mayor neto de las 16 pruebas sobre USTECc, con 284 trades, ambas mitades positivas, un hit rate de 51% (el resto de la ronda queda entre 23% y 40%), break-even de 2,78 bps (5,6x) y mantener la misma exposición neta da -0,06%: no vive de la deriva del índice.
- **Lo que le falta.** t ≈ 1,3 sobre las 60 ventanas (p ≈ 0,19), por debajo de lo que alcanza la mejor de 10 a 16 estrategias de ruido (≈ 1,5 a 1,8); las 5 mejores ventanas suman +3,80% y las otras 55 pierden ~0,4%; 32/60 ventanas positivas frente al 60% pre-registrado; el ridge no entrenó, así que no hay prueba de señal; el DSR de 0,431 cuenta 10 trials, no los 16 backtests sobre las mismas ventanas ni la búsqueda entre definiciones SMC; 243 de 393 entradas son cortos en un mercado alcista.
- **El 99% aleatorio no es una comparación igual a igual.** El control rota todo el vector `side`, incluidas las filas que la emulación mantuvo hasta las barreras del camino original: tras rotarlo, el motor reentra cuando una barrera salta con el lado aún activo, así que los sorteos hacen más trades y pagan más costos que la regla, y caen también de noche, cuando la regla nunca opera. La mediana de -0,55% está probablemente sesgada a la baja.
- **Salidas.** Ganancia media 12,0 USC contra pérdida media 11,3 USC (pago 1,06): como en la 65, el objetivo de 2R casi no se alcanza antes de las 15:45 y la regla funciona como mantener la dirección hasta el cierre.

### 3.4 Hallazgos transversales

1. **Los casi aciertos con poca historia eran suerte.** `kalman_trend_initiation_volume_1h` y `tsmom_volume_confirmed_4h` parecían prometedores con 10 ventanas y se desvanecieron al probar ~3 años.
2. **La mayoría de las reglas contratendencia no tuvo ventaja bruta** (`liquidation_flush_absorption_15m`, `price_flow_divergence_extreme_15m`, `vwap_stretch_deceleration_15m`, `funding_window_crowding_fade_15m`, `climax_reversal_1h`, `thin_volume_move_fade_1h`). La que sí tuvo bruto positivo es `failed_breakout_spring_upthrust_1h`, que no se apoya en un movimiento estirado sino en un nivel rechazado dentro de la misma barra; y `kalman_gap_calm_reversion_1h`, que solo opera en régimen calmo.
3. **Los costos pesan más cuanto más corto es el cadence.** Pasar la misma regla de flujo de 1h a 4h convirtió un resultado de -1,83% en +1,06%.
4. **Un IC significativo no garantiza una estrategia, y uno nulo no la descarta.** `round_number_fresh_break_1h` tuvo el IC más alto de la ronda 4 (+0,087, t 4,38, inflado por features en dólares no estacionarias) y un bruto negativo; `failed_breakout_spring_upthrust_1h` tuvo un IC nulo y +9,94%. El IC se mide en todas las horas; las reglas operan un 1 a 3% de ellas con salidas fijas.
5. **Lo que dio neto positivo en la ronda 4 son eventos extremos con volumen y régimen.** Las reglas con neto positivo y bruto sólido (23, 25 y 27, más la 28 con menor margen) operan barras extremas con volumen alto. Junto con la 20 (marubozu), reglas con mecanismos distintos dan resultados parecidos sobre las mismas 900 días, lo que sugiere que el factor común (el evento de volumen y la mecánica de las barreras) hace el trabajo y la dirección poco. Un control con la dirección invertida sobre los mismos disparos lo decidiría y no se ha hecho.
6. **Estandarizar por un modelo de volatilidad mejoró el margen de costos, no la significación.** La 25 (GARCH) y la 27 (Kalman más GARCH) tienen los mayores break-even del workspace (8,91 y 10,86 bps), pero también las muestras más pequeñas (162 y 128 trades) y operaciones agrupadas. El HMM (28) no mejoró a la regla de GARCH.
7. **El Deflated Sharpe de 0,95 es muy exigente para estas muestras.** Ninguna estrategia estuvo cerca; con un Sharpe de ~0,9 en 2,5 años no se alcanza con ningún número de trials. Bajar el umbral a 0,80 o 0,90 no cambiaría ningún veredicto.
8. **La ronda LINKUSDT 29 a 36 confirmó que el IC del modelo no certifica la estrategia.** El MFI (36) tuvo uno de los IC más altos de la ronda (+0,119, t 3,31) y perdió 7,89% bruto con 24,1% de acierto; Aroon (30) tuvo +0,159 (t 2,82) y perdió 1,23% bruto. En cambio la única con neto positivo (32, stochastic) tuvo IC +0,142 y un payoff de 1,88 que sobrevivió el costo en parte, aunque no el 2x.
9. **Seis de las ocho reglas de 4h con vista diaria perdieron antes de costos** (29, 30, 33, 35, 36 y marginalmente 34 con +0,55% bruto); las dos con bruto positivo (31 OBV +1,11%, 34 EMV +0,55%) se quedaron sin margen de costos. La única con neto positivo (32) tenía el segundo mayor bruto de la ronda (+5,03%) y un payoff 1,88, pero su break-even de 10,13 bps no alcanza 2x.
10. **La muestra dejó de ser el límite principal en esta ronda:** seis de ocho superaron 100 trades (98 en 31 y 68 en 29 son la excepción), así que el veredicto fue por costos, DSR y control aleatorio, no por falta de trades. Solo la 32 supera el percentil 50 del control aleatorio; las otras siete quedan entre el percentil 2 y el 39.


11. **En oro 2024-2026 dominaron las tendencias largas y el sesgo largo:** las reglas long-only con estado enganchado (VWAP 40, HMA24, Keltner, Ichimoku) dieron netos +6% a +10,9% y Sharpe 1,1 a 1,5; las dos únicas con neto negativo (37 y 38) fueron la regresión con aceleración y el retroceso RSI 1h.
12. **El costo no fue la restricción en oro:** el break-even de las seis positivas fue 4,5x a 12,3x el costo asumido (1 bps por lado); el cuello fue el Deflated Sharpe, el control aleatorio y en varias las ventanas positivas.
13. **El control aleatorio castiga estados persistentes de alta exposición:** Keltner, Ichimoku y Bollinger-EURUSD quedaron en percentiles 52-74%; estados con timing más selectivo (HMA 98%, VWAP 88%, rebote Bollinger 84%) lo superaron. En un mercado alcista, rotar la misma señal conserva la exposición larga y captura gran parte de la deriva.
14. **El único experimento cross-asset (41, EURUSDc conductor + correlación) rindió menos que las variantes solo-oro** (41 +4,07% vs 40 +10,86%): el filtro de dólar redujo exposición y no añadió edge en esta muestra. El activo de referencia se validó como contexto, no se operó ni se simuló.
15. **El IC del modelo no certificó la estrategia:** la 38 tuvo IC muy negativo y significativo (-0,123, t -5,64) y perdió; la 44 tuvo el mejor IC (+0,074, t 2,30) y el mejor neto; la 41 y la 42 con IC moderado quedaron lejos del aleatorio; la 43 con IC nulo (+0,000) logró 84% aleatorio y 5/7.
16. **Deflated Sharpe a 8 trials sobre 900 días es el límite:** la 44 se quedó a 0,010 del umbral (0,940). El DSR del motor usa los Sharpe nativos por barra registrados en el workspace y mezcla cadencias (la 38 en 1h se penaliza frente a las de 4h); es una limitación del motor, no cambia el veredicto (la 38 perdió antes de costos).
17. **La búsqueda real superó la registrada:** 8 backtests de oro registrados, más los runs de ridge (no cuentan para el DSR) y la selección pre-validación en entrenamiento de las estrategias 43 y 44 (no contada); el DSR de esas dos es optimista y ningún veredicto cambia a rentable.
18. **En ETH, el residuo frente a BTC no da ventaja en ninguna dirección.** Ni la convergencia de ETH hacia un movimiento de BTC con volumen (45) ni la continuación de un residuo propio de ETH con volumen y flujo (46) superan a la entrada aleatoria. A 1h no hay un retraso explotable entre los dos activos.
19. **El flujo agresor que no movió el precio lo mueve después.** La 48 apostó a que los pasivos absorbían el flujo contrario a la tendencia diaria y no superó a ningún sorteo aleatorio, con un IC significativamente negativo (-0,081, t -3,39). Invertir la regla sería una estrategia nueva elegida tras ver el resultado; no se probó.
20. **Lo que mejor resistió en ETH es una regla con hora fija y dirección del día.** La 47 decide una vez al día, a la misma hora, sobre el camino del día UTC: pocos disparos, concentrados en el momento en que entra flujo nuevo (la sesión de EE.UU.). Es la de mayor margen de costos y la única con la dirección confirmada por un control invertido. Ese control, pendiente desde la ronda 4, ahora existe para una candidata.
21. **El motor cuenta los trials por símbolo.** Cambiar de activo reinicia el contador del Deflated Sharpe aunque la búsqueda venga de un activo muy correlacionado sobre los mismos días; el 0,797 de la 47 no es comparable con el 0,000 de las candidatas de BTC.
22. **Una regla de velas con stop en la propia vela depende de la escala.** En la 49, con el stop en la apertura de la envolvente, el stop mediano fue de 11 bps en 5m, 24 bps en 15m y 47 bps en 1h. En 5m los costos son 9 veces el bruto. En 15m aparece una ventaja bruta de +10,9% que un spread de 1 bps borra. En 1h el bruto cambia de signo (-10,9%) y la regla queda peor que el 99% de las velas al azar. Que el signo se invierta entre temporalidades vecinas es lo que se espera del ruido.
23. **La divergencia en volumen repite el patrón de la envolvente.** En la 50, operar en contra de una vela pequeña con mucho volumen da una ventaja bruta en 5m (+15,7% sin costos, supera al 98% de los sorteos y operar a favor de la vela pierde -18,7%), pero la ventaja desaparece en 15m y 1h (supera solo al 13%). Una ventaja que existe solo en la temporalidad más corta, donde el costo pesa más, y se pierde al ampliar la escala no es operable. Con 5 variantes de reglas de velas sobre los mismos 900 días de BTC, la de 5m está dentro de lo que el azar produce.

24. **En EURUSDc 1h ninguna de las ocho quedó rentable ni con neto positivo:** las ocho superan 100 trades y pierden tras costos (entre -0,16% y -1,88%). La mejor en neto es la 53 (Williams %R asiático, -0,16%) y la única con break-even apreciable es también la 53 (0,24 bps, 0,49x); el resto tiene break-even 0 o 0,03-0,15 bps, lejos del 2x.
25. **El bruto positivo existió en cuatro, pero los costos lo consumieron:** 53 (+0,32 USD bruto, 0,68 USD de costos), 58 (+0,24 USD, 0,88), 54 (+0,24 USD, 3,03) y 55 (+0,09 USD, 1,03). Con 0,5 bps por lado en EURUSD 1h el margen de una regla discrecional es demasiado fino: las dos únicas con margen tienen payoff <1 (0,91 y 0,93) y ~43% de ventanas positivas.
26. **El IC del modelo no certificó la estrategia en EURUSDc:** la 55 tuvo IC +0,051 (t 3,28, p 0,001) y bruto +0,09 USD con neto -0,42%; la 51 IC +0,039 (t 2,34) y bruto -0,38 USD; la 53 IC +0,037 (t 2,00) con neto -0,16%. En cambio la 52 (IC 0,000) y la 56 (IC -0,013) perdieron antes de costos. El ridge en todos los casos fue solo diagnóstico.
27. **Reversión de sesión y tendencia se repartieron el fracaso en EURUSD:** las reversiones (53 Asia, 52 fix, 56 UO, 51 pivotes) dieron un bruto positivo pequeño (53: +0,32 USD, break-even 0,24 bps, 0,5x) y tres pérdidas brutas; las tendencias con filtro 4h (54 KAMA, 55 Vortex, 58 TRIX) dieron brutos de +0,24, +0,09 y +0,24 USD con 180-621 trades y payoff 0,93-1,41, todos por debajo de costos. Ninguna superó el 67% del control aleatorio (se exige 95%).
28. **El activo de referencia no añadió edge en EURUSD 1h:** la 57 (oro→dólar con correlación 120/24 y desplazamiento de 4 barras) perdió -1,78 USD antes de costos con 328 trades; junto con la 41 (EURUSD como contexto del oro) el cross-asset no rindió en esta muestra. Su primer run de diagnóstico falló por NaN en las correlaciones (corregido con `fill_nan(None)` antes del backtest; queda registrado).
29. **La selección de la ronda EURUSDc fue por frecuencia pre-validación:** umbrales y ventanas se fijaron contando disparos en [2022-09-01, 2024-03-15) sin leer retornos; aun así la búsqueda real incluye los runs de ridge y los conteos, y el DSR del motor solo cuenta los 8 backtests de EURUSDc (1 a 8). Ningún veredicto cambia a rentable.

30. **En el Nasdaq 100 CFD intradía, las reglas de patrón sobre swings no tuvieron ventaja bruta.** El doble suelo/techo (61), la divergencia del RSI (62) y el retroceso al VWAP de sesión (64) perdieron antes de costos o quedaron en cero bruto y supusieron al 6% a 49% de los sorteos aleatorios: con stops estructurales sobre swings de 5m y 15m, el nivel se rompe más a menudo de lo que la tendencia sigue.
31. **El gap de apertura muestra una tendencia débil a continuar, no a llenarse.** Desvanecer gaps moderados con volumen fino (60) perdió -1,42% con 25% de aciertos; seguir gaps confirmados con volumen (63) ganó +1,02% con 3,7x de margen de costos, pero sin superar al aleatorio al 95%. El cierre fuerte del día anterior (66) no continuó: sus entradas quedaron por debajo del 99% de los sorteos.
32. **Lo único que superó al control aleatorio fue un cruce de medias con la tendencia y el volumen (65).** Es la regla más simple de la ronda y la única con margen de costos amplio (7,3x), pero su IC sobre todas las horas es nulo, la ganancia vive en pocas ventanas y el DSR queda lejos de 0,95.
33. **Con stop estructural y cierre a las 15:45, el objetivo de 2R casi nunca se alcanza.** Los stops medianos están entre 1,8 y 3,9 ATR de 15m (o de 5m), el objetivo queda a 4 a 8 ATR y la mayoría de los trades salen por tiempo o por break-even; el resultado de cada regla depende más de la dirección media hasta el cierre que de la relación 1:2. Ese pago no es comparable uno a uno con el de las rondas anteriores (stop y objetivo en ATR).
34. **Los umbrales de libro dan pocas señales intradía en el índice.** El doble suelo de Murphy en 15m dio 29 entradas en 7 años, el gap-and-go con volumen 1,2x dio 95 y el retroceso al VWAP con pendiente de 0,5 ATR dio 85; se relajaron antes de correr contando solo entradas. Cada umbral que se ajusta así es un grado de libertad que el DSR del motor no cuenta.
35. **El diagnóstico de señal del motor no sirve para reglas de una decisión al día.** Con features solo en la barra de decisión el ridge no entrena (menos de 50 filas por fold) y con features constantes en el día el IC diario es indefinido; para esas reglas el control aleatorio del backtest es la única prueba de la señal.
36. **Los barridos de liquidez SMC no dieron reversiones en el Nasdaq CFD.** Las tres reglas que compran (venden) el regreso tras un barrido o la falla de un desequilibrio (67 barrido del día anterior con CHoCH, 70 mínimos iguales, 72 FVG invertido) perdieron ya antes de costos y quedaron por debajo del 96% de los sorteos aleatorios. Junto con la 60 (desvanecer gaps) y la 61 a 62 (patrones de giro), las reglas de reversión intradía sobre USTECc no tienen ventaja bruta con stops estructurales.
37. **Lo que mejor resistió es continuación tras ruptura con volumen.** La 68 (BOS con FVG y retroceso) y la 65 (cruce de medias con la tendencia y volumen) son las dos únicas inconclusas de USTECc; ambas entran a favor de un movimiento que ya rompió con participación y ambas viven de pocas ventanas de caídas con sesgo corto. Si sus ventanas ganadoras coinciden, son una sola apuesta a días bajistas, no dos ventajas.
38. **La zona de entrada SMC (order block, premium/discount, Silver Bullet) no añadió timing.** La 69, la 71 y la 74 tienen neto positivo pequeño (+0,05% a +0,21% anual) pero quedan entre el 80% y el 93% del control aleatorio, y dos de ellas no llegan al 2x de costos: el filtro de zona reduce las entradas sin mejorar su calidad.
39. **La única señal significativa de la ronda tiene signo inestable.** El ridge de la 73 (barrido nocturno y apertura de medianoche) dio un IC de -0,055 (t -3,38): la relación ajustada en 60 días se invierte en los 30 siguientes. Operar la regla invertida sería un trial nuevo elegido después de ver el resultado.
40. **El control aleatorio del motor favorece a las reglas que emulan sus barreras.** Al rotar un `side` mantenido hasta las barreras del camino original, los sorteos reentran tras cada barrera del camino rotado y pagan más costos; junto con la rotación sobre horas en que la regla no opera, los percentiles altos (88% a 99%) de esta ronda y de la anterior están inflados. Un control limitado a la ventana de entrada y con el mismo número de trades es requisito antes de fiarse de él.
41. **La divergencia SMT con el S&P 500 no rescató el barrido de swings.** Exigir que US500c no confirme el nuevo extremo de USTECc (75) dio 513 entradas con stops muy cercanos (mediana 0,93 ATR de 5m), 27% de aciertos y un bruto negativo; supera solo al 16% de los sorteos. Con la 67, la 70 y la 72, son cuatro lecturas SMC de "barrido y recuperación" sobre el Nasdaq CFD y las cuatro pierden antes de costos.


## Anexo A. Cómo se evaluó

| Elemento | Valor |
|---|---|
| Activo y fuente | BTCUSDT perpetuo, Binance `aggTrades` (volumen real y lado agresor), 2023-10-01 a 2026-12-10 |
| Holdout sellado | 2026-10-26 a 2026-12-10: no se leyó nunca |
| Validación | Walk-forward con entrenamiento de 60 días y ventanas de validación de 30 días, purga igual al horizonte de la etiqueta |
| Ronda 1 (8 estrategias, 15m) | 4 ventanas (120 días), datos desde 2026-04-01 |
| Ronda 2 (8 estrategias, 1h y 4h) | 10 ventanas (300 días), datos desde 2025-10-01 |
| Ronda 3 (4 re-tests, ~3 años) | 30 ventanas (900 días, 2024-05-09 a 2026-10-25), datos desde 2023-10-01 |
| Ronda 4 (8 estrategias nuevas, 1h) | Mismas 30 ventanas y datos desde 2023-10-01. Los parámetros congelados del GARCH(1,1) y del HMM se ajustaron con datos anteriores a 2024-05-09 (antes de la primera ventana de validación de todos los folds) |
| Cuenta simulada | 10.000 USD, riesgo del 1% por operación, tope de concentración del 25% del capital, apalancamiento 10 |
| Salidas (iguales para todas) | Stop de 2 ATR y objetivo de 3 ATR, más un tiempo máximo de permanencia propio de cada regla |
| Ejecución | Orden en la apertura de la barra siguiente; si una barra toca stop y objetivo, gana el stop |
| Costos | Comisión 0 y half spread de 1,0 bps por fill (supuesto: un broker que cobra solo spread); barrido de 0 a 50 bps |
| Fuera del modelo | Funding y swaps; los objetivos se llenan al tocarse sin costo (favorece el resultado) |
| Ronda 5 (8 estrategias nuevas, 4h + vista 1d, LINKUSDT) | 6 ventanas de 35 días (210 días, 2026-02-03 a 2026-08-31), datos desde 2025-10-01; 1d cerrado con `mtf.on_closed` (y 1d en formación solo en la 31); costos maker 2 / taker 5 bps + 1,0 bps half spread estimado; perfil con stop 2 ATR, objetivo 4 ATR y break-even a 2 ATR; holdout [2026-09-01, 2026-12-13) sellado y nunca leído |
| Ronda 6 (8 estrategias nuevas, oro XAUUSDc) | 4h (7 reglas) y 1h (38) sobre XAUUSDc OTC CFD (Dukascopy XAUUSD 1m, proxy de volumen `volume_ticks` autorizado); 30 ventanas de 30D = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01, holdout [2026-09-01, 2026-12-15) sellado y nunca leído; cuenta 22.484,66 USC = 224,85 USD, contrato 1,0 oz/lote, lote mínimo 0,01; costos maker 0,5 / taker 0,5 bps + 0,5 bps half spread estimado por fill; stop 2 ATR, objetivo 4 ATR, break-even 2 ATR; swaps no modelados y excluidos; EURUSDc (1461 días validados, 2022-09-01 a 2026-08-31) solo como contexto en la 41; 43 y 44 preseleccionadas en entrenamiento [2020-01-01, 2024-03-15) sin leer validación (búsqueda extra no contada en el DSR) |
| Ronda 7 (4 estrategias nuevas, ETHUSDT, 1h) | ETHUSDT perpetuo, Binance `aggTrades` (volumen real y lado agresor) guardado como velas de 1 minuto (1167 días, 2023-10-01 a 2026-12-10); mismas 30 ventanas de 30 días que la ronda 4 (2024-05-09 a 2026-10-25), holdout [2026-10-26, 2026-12-11) sellado y nunca leído; mismos costos, cuenta y salidas que las rondas 1 a 4; contrato de Binance USD-M (lote mínimo y paso de 0,001, máximo 2.000); BTCUSDT solo como contexto en la 45 y la 46; vista diaria con `mtf.forming_bars` (47) y `mtf.on_closed` (47 y 48); presupuesto de 4 declarado antes de empezar |
| Ronda 8 (8 estrategias nuevas, EURUSDc 1h) | 1h largo/corto sobre EURUSDc OTC CFD (Dukascopy EURUSD 1m, proxy `volume_ticks` autorizado por el usuario el 2026-12-16); 30 ventanas de 30D = 900 días (2024-03-15 a 2026-08-31), datos desde 2022-09-01, holdout [2026-09-01, 2026-12-15) sellado y nunca leído; etiqueta `fwd_ret_4h`; cuenta 22.484,66 USC = 224,85 USD, contrato EURUSDc 1000 EUR/lote, lote mínimo 0,01, paso 0,01, máximo 200 (leído de MT5 Exness `symbol_info` el 2026-12-16; swap_long -5,8 / swap_short 0,0 no modelados); costos maker 0,25 / taker 0,25 bps + 0,25 bps half spread estimado por fill (0,5 bps por lado, ~1,8x el spread vivo de 6 puntos); stop 2 ATR, objetivo 4 ATR, break-even 2 ATR; la 57 usa XAUUSDc como contexto (no operado ni simulado) y su primer run de diagnóstico falló por NaN en las correlaciones (corregido antes del backtest) |
| Ronda 9 (8 estrategias nuevas, USTECc intradía) | 15m (seis reglas) y 5m (61 y 62) largo/corto sobre USTECc (Nasdaq 100 CFD OTC, Exness cuenta Cent, velas de 1 minuto exportadas de MT5 con volumen de ticks), solo sesión de contado de Nueva York y plano a las 15:45; 60 ventanas de 30D = 1800 días (2021-07-12 a 2026-06-16), datos desde 2019-07-16, holdout [2026-06-16, 2026-12-16) sellado y nunca leído; etiqueta `fwd_ret_1h`; cuenta 10.000 USD, riesgo 1%, tope de concentración 25%, apalancamiento 10, contrato USTECc de MT5 (lote mínimo 0,05, paso 0,01, máximo 500); comisión 0 y 0,5 bps de half spread supuesto; **stop estructural** (nivel de invalidación de cada estrategia más 0,25 ATR), objetivo 2R y break-even a 1R, el perfil de riesgo del usuario desde el 2026-12-17; swaps no modelados (sin posiciones nocturnas); presupuesto de 8 |
| Ronda 10 (8 estrategias Smart Money Concepts, USTECc intradía) | Mismo esquema que la ronda 9 (datos, 60 ventanas, holdout, costos, cuenta, contrato, stop estructural, objetivo 2R, break-even 1R, plano 15:45); 15m (68, 69 y 72) y 5m (67, 70, 71, 73 y 74), la 71 con estructura de 1h cerrada (`mtf.on_closed`); definiciones causales propias de swing, BOS, CHoCH, FVG, order block y pools de liquidez (el libro no tiene código para ellas); emulación de barreras con R desde el fill y break-even al nivel que cubre costos; presupuesto de 8, más la 75 pedida por el usuario con US500c (exportado de su MT5 el 2026-12-17, 2019-07-16 a 2026-12-15, volumen de ticks) solo como contexto, unido por hora de cierre exacta |

**Criterios de rentabilidad** (valores por defecto del plugin, fijados antes de correr y sin cambios): retorno neto positivo; al menos 100 trades; al menos 60% de las ventanas positivas; break-even de costos de al menos 2x el supuesto; Deflated Sharpe de al menos 0,95 con los trials acumulados; drawdown bajo el primer nivel de la escalera de riesgo; y superar al 95% de los sorteos de la misma señal con timing aleatorio y las mismas salidas.

Todas las reglas usan volumen de forma explícita y construyen sus señales con progresiones sobre una ventana declarada (variaciones acumuladas, pendientes, conteos de secuencia, razones de volumen), no con niveles de una sola barra.

Las reglas, los parámetros y `features.py` de la ronda 3 son idénticos byte a byte a los de la ronda 2. Sus 20 primeras ventanas (anteriores a 2025-12-31) no las había visto ninguna estrategia del workspace; las 10 últimas ya se habían usado.

## Anexo B. La candidata más fuerte: `marubozu_volume_continuation_1h_3y`

Estado: **inconclusa**. Los números no demuestran un edge operable.

- **Sin look-ahead.** Se revisaron la lógica aproximada de barreras en `signals`, el timing (decisión al cierre, ejecución a la apertura siguiente, stop primero, ATR de la barra anterior) y la purga. No hay fuga de información, y el holdout sigue sellado. La revisión la hicieron un agente de sesgos y otro de interpretación de resultados.
- **Costos: el punto decisivo.** El bruto es de unos 9 a 11 bps por ida y vuelta, del mismo tamaño que el break-even. Con un half spread real de 5 bps o más el resultado se anula (a 5 bps: -0,04%; a 10 bps: -14,4%). Los objetivos no pagan costo y el funding no está modelado. El spread real del instrumento en el broker no se ha medido.
- **Régimen.** Toda la ganancia viene de las primeras 20 ventanas (+11,93%, 13 de 20 positivas); las últimas 10 quedan planas (-0,22%). Con 10 ventanas no se distingue ruido de decaimiento.
- **Deflated Sharpe.** El motor reúne todas las pruebas registradas sobre el símbolo, de 15m, 1h y 4h, lo que infla la penalización. Aun así, incluso con un solo trial la probabilidad de Sharpe positivo es de ~0,92: un Sharpe de 0,88 en ~2,5 años no alcanza 0,95 con ningún número de trials. El 0,000 indica que la muestra es corta, no que la probabilidad de un edge real sea cero.
- **Muestra.** El error estándar del Sharpe es ~0,6; 18 de 30 ventanas positivas no se distingue de una moneda (p binomial ≈ 0,18). Las 30 ventanas son cortes de una regla fija, no 30 confirmaciones independientes.
- **Control aleatorio.** Conserva la mezcla de lados, los tiempos de permanencia y las salidas, pero entra en periodos más calmados que la señal, así que no aísla la señal de la mecánica de las barreras tras un pico de volatilidad ni de la deriva del lado largo.
- **Búsqueda.** El motor cuenta 20 trials; la búsqueda real es mayor (parámetros elegidos mirando conteos de entradas, estrategias diseñadas y no corridas, y la decisión de re-testear esta tras un resultado nulo).

## Anexo B2. Revisión independiente de las candidatas 23 y 25

Estado: **inconclusas**. Las revisó un agente de sesgos y otro de interpretación de resultados, sin acceso al holdout.

- **Sin look-ahead ni fuga.** Los extremos previos, las bases de volumen y las ventanas móviles excluyen la barra actual o usan solo filas anteriores; el disparo se lee al cierre y se ejecuta en la apertura siguiente; los parámetros del GARCH se ajustaron antes de la primera ventana de validación. El holdout sigue sellado.
- **Pruebas múltiples.** 27 y 28 backtests registrados sobre las mismas 900 días; la búsqueda real es mayor (rejillas de conteo de entradas, estrategias diseñadas antes, constantes heredadas de rondas anteriores). El estadístico t por operación (~1,6 a 1,7 aproximado, menor si se agrupan operaciones) es el que alcanza la mejor de ~27 estrategias de ruido.
- **Ventanas.** 18 de 30 es exactamente el mínimo; una ventana que cambie de signo hace fallar el criterio. Dividir en 20 y 10 ventanas es un chequeo de estabilidad sobre una sola pasada de datos, no una prueba fuera de muestra.
- **Control aleatorio.** El nulo no está centrado en cero (las medianas de los sorteos pierden más que el costo: -1,70% en la 25 y -5,54% en la 23); el percentil tiene un error estándar de ~1,4 puntos con 200 sorteos, así que el 96% de la 25 pasa por ~1 error estándar; y el control no separa la dirección de "operar tras un evento de volumen alto".
- **Costos.** Bien aplicados en el motor, pero con un half spread plano de 1 bps en la barra siguiente a un evento extremo, objetivos sin costo y sin funding. Con costos de ejecución completos los break-even bajarían hasta un 15%.
- **Detalles menores.** Un disparo del mismo sentido en la barra t+12 se acepta y alarga la posición más de 12 barras; es posible reentrar tras un stop del motor que la caminata aproximada de barreras no vio (un par de operaciones). Ambos son causales y pequeños.
- **Prueba más informativa pendiente.** La regla congelada sobre datos nuevos (meses nuevos u otro perpetuo líquido), con el número de trials declarado de antemano y un spread medido; antes, el reparto largos/cortos y un control con la dirección invertida sobre los mismos disparos.

## Anexo B3. Revisión independiente de la candidata 32

Estado: **inconclusa**. La revisó un agente de sesgos y otro de interpretación de resultados, sin acceso al holdout.

- **Lectura de resultados.** +2,03% neto sobre 210 días (+3,55% anualizado, extrapolación ruidosa), 110 trades, 4/6 ventanas positivas, payoff 1,88, drawdown 2,12% y Sharpe anualizado +0,56. Pasa neto positivo, mínimo de trades, ventanas positivas y drawdown; falla el múltiplo de costo (break-even 10,13 bps = 1,7x, frente a 12 bps para 2x), el Deflated Sharpe (0,026 con 28 trials acumulados) y el percentil aleatorio (85% frente a 95%).
- **Costos: el punto decisivo.** El bruto es +5,03%; comisiones 2,48% más slippage 0,49% consumen el 59% del bruto. A 2x el costo asumido el neto sería de unos -0,9%; el margen que falta es de 1,9 bps (18%). Los objetivos se llenan al tocarse sin cola, el spread real no está medido y el funding no está modelado.
- **Concentración y muestra.** La ventana 1 aporta +2,07% de los +2,03% totales; las otras cinco suman ≈0,00% (+0,08, -1,69, -0,49, +1,14, +0,96). La expectativa es +0,018% del capital por trade (~0,018R al 1% de riesgo); uno o dos trades pueden borrarla. El error estándar del Sharpe anualizado en 0,575 años es ~1,3, así que +0,56 está a ~0,4 errores estándar de cero incluso antes de deflactar. 110 trades apenas superan el piso de 100.
- **Búsqueda.** El motor cuenta 28 trials sobre LINKUSDT (24 previos + 8 nuevos); no cuenta los 8 configs ridge (1 por experimento), ni las tres calibraciones de frecuencia pre-validación (Aroon de 70/30 a oscilador por cero, OBV de rango 3 a 4 ATR, EMV de techo de volumen 1,2 a 1,5), ni la búsqueda efectiva heredada de O(10²). Todo eso solo baja el DSR; ningún veredicto cambia.
- **Auditoría de sesgos.** Sin look-ahead ni fuga en `features.py`/`strategy.py` ni en `mtf.on_closed` (solo ventanas móviles causales y la última barra diaria cerrada; el estocástico diario no usa la barra en formación); timing de ejecución, costos y perfil de riesgo coinciden con el motor; holdout [2026-09-01, 2026-12-13) sellado y sin ningún archivo posterior a 2026-08-31. El DSR de 0,026 cuenta 28 de los 32 backtests finales (24 previos + 8 nuevos), no cuenta los 8 configs ridge ni las tres calibraciones de frecuencia pre-validación; corregir el conteo solo lo baja. Veredicto de la revisión: "no profitable strategy was found; the candidate is inconclusive only" está respaldado.
- **Holdout.** [2026-09-01, 2026-12-13) nunca evaluado; las conclusiones valen solo para las 6 ventanas de validación. La candidata es una candidata, no una conclusión.

## Anexo B4. Revisión de las candidatas de oro 44 y 40

Estado: **inconclusas**. Revisión de consistencia de este documento (look-ahead, datos, costos, muestra, DSR, control aleatorio y holdout); ninguna es rentable según los siete criterios.

- **Lectura de la 44 (`gold_hma_trend_volume_4h`):** +8,06% neto (+3,19% anualizado) en 900 días, 214 trades, 22/30 ventanas positivas, payoff 1,83, Sharpe 1,53, drawdown máximo 0,85%, break-even 10,41 bps (10,4x el costo asumido), percentil aleatorio 98% e IC del ridge +0,074 (t 2,30, p 0,023). Pasa 6 de 7 criterios y falla solo el Deflated Sharpe (0,940 con 8 trials frente a 0,95). La 40 (`gold_rolling_vwap_trend_4h`) suma +10,86% neto (+4,27% anualizado), 246 trades, 19/30 ventanas, Sharpe 1,38, drawdown 1,10%, break-even 12,30 bps (12,3x) e IC +0,038 (t 0,93); pasa 5 de 7 y falla DSR (0,881) y aleatorio (88%).
- **Sin look-ahead ni fuga:** la HMA y el VWAP móvil se calculan solo sobre barras operadas con ventanas causales; el estado enganchado es una recursión hacia adelante sobre cierres pasados; la máscara de sesión usa el timestamp de cierre (tiempo de ejecución de la apertura siguiente) y es causal; los tests de truncamiento de `features.py`/`strategy.py` pasan y el holdout [2026-09-01, 2026-12-15) nunca se cargó (los archivos crudos y validados terminan el 2026-08-31).
- **Dirty data y volumen:** los datos son velas Dukascopy XAUUSDc de 1 minuto agregadas a 4h; las barras planas de sesión cerrada tienen volumen cero y no entran en los indicadores; el volumen es el proxy de actividad/ticks `volume_ticks` autorizado por el usuario (no volumen real negociado) y puede distorsionar las features de volumen y el VWAP ponderado.
- **Costos, ejecución y riesgo:** costos maker 0,5 / taker 0,5 bps más 0,5 bps de half spread estimado por fill (1,0 bps por lado en órdenes de mercado), stop 2 ATR, objetivo 4 ATR, break-even a 2 ATR que cubre costos, riesgo 1% y tope de concentración 25% sobre 22.484,66 USC; el lote mínimo de 0,01 oz y el tope del 25% dominan el tamaño y hacen que el riesgo efectivo sea menor que el 1% nominal (4 y 2 señales omitidas por lote mínimo en 44 y 40). Los swaps no se modelan y quedan excluidos; los objetivos se llenan al tocarse sin cola, lo que favorece el resultado.
- **Muestra, búsqueda y DSR:** 8 backtests de oro registrados sobre las mismas 900 días; el DSR de la 44 (0,940) ya está por debajo de 0,95 y es optimista porque la longitud HMA24 se eligió en dos tramos de entrenamiento [2020-01-01, 2024-03-15) (y la 43 también tuvo screening de entrenamiento), búsqueda que el motor no cuenta. El DSR del motor además mezcla Sharpe nativos por barra de cadencias distintas (la 38 en 1h frente a las de 4h). Con Sharpe ~1,5 en 2,5 años, el error estándar es ~0,6.
- **Control aleatorio y régimen:** la 44 supera al 97,5% de 200 rotaciones aleatorias de su misma señal (mediana +2,89%, 5-95% -0,94%..+7,35%) y la 40 al 88,5% (mediana +7,43%, 5-95% +2,47%..+11,97%); el período de validación 2024-2026 es un régimen alcista fuerte del oro y las reglas son long-only, por lo que la persistencia fuera de ese régimen no está probada.
- **Veredicto de revisión:** ninguna estrategia de oro cumple los siete criterios; la 44 es una candidata fuerte (6/7, falla DSR por 0,010) y la 40 una candidata secundaria (5/7). El holdout sigue sellado y solo se evaluaría una vez, con el pipeline congelado, si el usuario lo pide. La siguiente evidencia útil es la regla congelada en meses nuevos o datos con volumen real y spread medido, no ajustar umbrales sobre estas ventanas.

## Anexo B5. Revisión independiente de la candidata 47

Estado: **inconclusa**. La revisaron un agente de sesgos y otro de interpretación de resultados, sin acceso al holdout.

- **Sin look-ahead ni fuga.** La vela diaria en formación acumula solo las horas del día hasta la decisión. El ATR diario y la base de volumen de 20 días usan solo días completos. La barra 14 del día UTC es la que cierra a las 14:00, y la orden se llena en la apertura siguiente.
- **Pruebas múltiples.** El motor cuenta 3 backtests sobre ETHUSDT. La familia de salidas, la confirmación por volumen y la cadencia de 1h vienen de 28 pruebas sobre BTCUSDT en los mismos 900 días, y la idea se eligió después de verlas. Con ~31 trials, la mejor de las estrategias de ruido alcanza un t por operación de ~2,0 y un Sharpe de ~1,6, el tamaño de este resultado. Contado así, el Deflated Sharpe estaría cerca de cero.
- **Señal.** El criterio de señal de su `research.md` (IC con intervalo HAC que excluya cero) no se cumple: el ridge sobre todas las horas da -0,021 (t -0,78). La regla opera solo a las 14:00 en ~12% de los días; no se calculó un IC restringido a esas filas.
- **Ventanas.** 18 de 30 es justo el mínimo, con una ventana en +0,04% y otra en 0,00%; un solo trade puede hacer fallar el criterio. Media por ventana +0,33%, desviación 1,10%, t ~1,65.
- **Costos.** Bien aplicados en el motor. Pero el barrido no cobra las salidas por objetivo (comisión maker 0, llenado al tocarse) y el funding queda fuera (la liquidación de las 16:00 UTC, y quizá la de las 00:00, caen dentro de la operación). El margen real es menor que 18,95 bps; los revisores lo sitúan cerca de +7% de neto.
- **Controles añadidos.** Los mismos disparos con la dirección invertida dan -9,07%. Días al azar a las 14:00 con dirección al azar y el mismo número de entradas por ventana: mediana -0,79%, la estrategia supera al 98% de 200 sorteos. Ninguno se registró como trial.
- **Prueba más informativa pendiente.** La regla congelada en datos nuevos (BTCUSDT en los mismos días, o meses nuevos de ETHUSDT), con el número de trials declarado antes, y el IC restringido a las filas de las 14:00.

## Anexo B6. Revisión independiente de la candidata 65

Revisión de sesgos (`bias-reviewer`) e interpretación de las métricas (`results-analyst`) de `ema_cross_trend_volume_15m` (USTECc, 15m), hechas el 2026-12-17 sobre su `run_log` y su código, sin leer el holdout ni correr nada.

- **Sin look-ahead ni fuga.** Las EMAs corren solo sobre velas de contado (filtro y unión por fila); la media de volumen usa `shift(1)`; el swing de 5 velas se acota a la sesión; el ATR se calcula sobre velas operadas; el nivel `invalidation` se conoce al cierre de la decisión. Hay tests de truncado y el motor recalcula señal y nivel sobre historias truncadas. El cargador se detiene antes de 2026-06-16.
- **La emulación de barreras no coincide del todo con el motor.** En `signals`, tras 1R el stop emulado pasa a 0,1 ATR más allá del cierre de la decisión, mientras el del motor es el nivel que cubre costos desde el fill (`offset_atr: 0`); además mide R desde el cierre y no desde la apertura siguiente. Un retroceso a menos de 0,1 ATR de la entrada hace que la estrategia salga por señal antes del break-even del motor. No lee el futuro y el efecto no tiene signo conocido; el motor no guarda los motivos de salida. La misma emulación está en las ocho estrategias de la ronda.
- **Muestra y concentración.** 175 trades en 4,9 años (unos 3 por ventana); media por ventana +0,048% con desviación de ~0,31% (t ≈ 1,2). Las tres mejores ventanas (2022-02, 2022-08 y 2025-03/04, meses de caídas) suman +2,49% de los +2,91%; sin las cuatro mejores, el resultado es negativo. Sesgo corto: 135 de 235 entradas.
- **Pago.** Hit rate 51%, ganancia media 16,2 USC contra pérdida media 15,0 (pago 1,08): el objetivo de 2R (unos 6,4 ATR de 15m) casi nunca se alcanza antes de las 15:45 y la regla funciona como "mantener en el sentido de la tendencia de tres sesiones hasta el cierre".
- **Deflated Sharpe.** El motor mezcla Sharpe por barra de 5m y de 15m sin convertirlos; en una sola base el DSR baja a ~0,48 con 7 trials, y menos con los 8 registrados ahora. Es además la mejor de 8: la probabilidad de que la mejor de 8 estrategias sin edge alcance el percentil 99 es ~8%.
- **Control aleatorio.** El motor rota la señal sobre todas las velas de cada ventana, noche y horas cerradas incluidas, mientras la regla solo entra de 10:00 a 14:45 y cierra a las 15:45. Frente a la dispersión de sus propias ventanas, +2,91% queda cerca del percentil 91, no del 99.
- **Señal.** El criterio de señal pre-registrado (IC del ridge con intervalo HAC que excluya cero) no se cumple: -0,001 (t -0,06). El ridge mide información lineal de 1h en todas las velas; la regla es un evento escaso sostenido hasta el cierre, y no se probó la señal a nivel de evento.
- **Costos.** Break-even de 3,66 bps (7,3x el supuesto); el barrido sigue positivo a 2 bps (+1,55%) y se vuelve negativo a 5 bps (-0,96%). Sin historia del spread antes de 2026-09-29 y sin slippage extra en stops de mercados rápidos, que es donde están las mejores ventanas.
- **Veredicto de ambas revisiones.** La medición es sólida para lo que hace el código, pero como evidencia de edge es débil y no se distingue de la suerte. No justifica abrir el holdout. Si se persigue: corregir la emulación (break-even a 0 y desde el fill), registrar motivos de salida, correrla como v2 (trial 9), con un control aleatorio limitado a la ventana de entrada de la sesión, el DSR con todas las pruebas en una misma frecuencia y resultados en R y sin las mejores ventanas.

## Anexo B7. Revisión independiente de la candidata 68

Revisión de sesgos (`bias-reviewer`) e interpretación de las métricas (`results-analyst`) de `bos_fvg_retrace_15m` (USTECc, 15m), hechas el 2026-12-17 sobre su código, su `strategy.md` y el código del motor, sin leer el holdout ni correr nada.

- **Sin look-ahead ni fuga.** Los pivotes se comparan solo con las velas ya cerradas a su derecha y se usan desde su confirmación; la ruptura de estructura y los setups recorren las velas de contado en orden (la fila i solo lee filas <= i) y un gap no puede disparar en su propia vela; las tres velas del FVG son de la misma sesión; la media de volumen usa `shift(1)`; la emulación de barreras lee la apertura de t+1 solo en filas j >= t+1. El cargador se detiene antes de 2026-06-16. No se ajusta ningún parámetro.
- **Estadística.** Media por ventana +0,055% con desviación 0,324% (t ≈ 1,31, p ≈ 0,19); Sharpe 0,49 en ~4,9 años (t ≈ 1,1). La mejor de 10 estrategias de ruido alcanza t ≈ 1,54 y la de 16, ≈ 1,77. Las 5 mejores ventanas suman +3,80%; las otras 55 pierden ~0,4%. Falla el 60% de ventanas positivas pre-registrado (53%).
- **Trials subestimados.** El DSR de 0,431 usa los 10 backtests registrados cuando corrió; sobre las mismas 60 ventanas hay 16 backtests (59 a 74), 16 runs de ridge y una búsqueda implícita entre definiciones SMC diseñadas tras ver la ronda 59 a 66. Con N >= 16 y en una sola frecuencia el DSR sería menor.
- **Control aleatorio no comparable.** El motor rota el vector `side` completo, incluidas las filas mantenidas hasta las barreras del camino original; con el camino rotado, el motor sale por barrera y reentra a la apertura siguiente con un stop nuevo, así que los sorteos hacen más trades y pagan más costos que la regla, y además caen de noche. La mediana de -0,55% está probablemente sesgada a la baja y el percentil de 99% inflado. Aun tomado al pie de la letra, la probabilidad de que al menos una de 16 estrategias de ruido llegue al 99% es ~15%.
- **Emulación frente al motor.** La emulación mide R desde la apertura sin slippage y fija el nivel que cubre costos en 2 x 0,5 bps; el motor lo hace desde el fill y escala el break-even con el costo de cada paso del barrido. A 0,5 bps la corrida es limpia (284 trades = 393 entradas menos 109 previas a la validación, sin reentradas ni omisiones), pero en los otros pasos del barrido y en la bisección del break-even el conjunto de trades cambia: las cifras del barrido (+4,02% / +1,18% / -3,30%) y los 2,78 bps no son del todo limpias, probablemente conservadoras. Los tests no comparan la emulación con el motor.
- **Ejecución y costos.** Los objetivos se llenan al tocarse sin slippage; si las velas de MT5 son de bid (no se confirmó en el exportador), los objetivos de los cortos (62% de las entradas) se activan sin el spread. Los stops pagan solo 0,5 bps, también en los datos de las 10:00 y las decisiones de la Fed a las 14:00. El spread supuesto se justifica con el de MT5 desde 2026-09-29, que cae dentro del período del holdout: es información de costos, no de retornos, y el spread de 2021 a 2026 nunca se midió.
- **Detalles.** El docstring de `base_view` dice que las velas de contado abren hasta las 15:55, pero en 15m el límite es 15:45 (el código es correcto). El registro de decisiones de la 68 y la 69 no recogía la corrección previa a cualquier corrida del nivel de invalidación (se sobrescribía en la fila del disparo); ya está anotada.
- **Veredicto de ambas revisiones.** El código mide lo que dice medir, pero como evidencia de edge la 68 no se distingue de la suerte después de la búsqueda sobre USTECc. No justifica abrir el holdout ni la prueba en la cuenta cent. Si se persigue: reparto largos/cortos en R por trade y por ventana y comparación con las ventanas ganadoras de la 65; control con la dirección invertida; control aleatorio limitado a la ventana de decisión con el mismo número de entradas por día, los mismos stops y el cierre a las 15:45; DSR en una sola frecuencia con los 16 trials y los conteos previos; motivos de salida registrados; IC a nivel de evento sobre las entradas de la regla.

## Anexo C. Limitaciones

- Un solo activo y unos 3 años de historia, con un régimen concreto. Las 28 estrategias comparten las mismas ventanas de validación.
- Los parámetros congelados del GARCH y del HMM se ajustaron con datos de 2023-10 a 2024-05 y se aplican durante 2,5 años: pueden estar desactualizados. Los priores del filtro de Kalman se declaran, no se estiman.
- Costos: comisión cero y half spread de 1 bps son supuestos; el spread real del instrumento no está medido. No se modela funding ni swaps.
- Los objetivos se llenan al tocarse sin costo ni cola, lo que favorece los resultados.
- Los retornos por ventana se componen desde un capital reiniciado (10.000 USD); no son una única curva de capital continua, y el drawdown reportado es el peor dentro de una ventana. La rentabilidad anual de la sección 1 extrapola ese retorno compuesto y no es una rentabilidad observada de 12 meses.
- El tope de concentración del 25% limita el tamaño real: el riesgo efectivo por operación es bastante menor que el 1% nominal.
- Las ventanas del re-test de 3 años se solapan en un tercio con las de la ronda 2, y las 20 ventanas inéditas lo son solo para cada estrategia concreta que se re-testeó.
- Los parámetros de algunas reglas (ventanas y umbrales) se eligieron mirando solo cuántas entradas producían, sin retornos, para alcanzar el mínimo de 100 trades; está declarado en cada `strategy.md`.
- La ronda LINKUSDT 29 a 36 usa un solo activo (LINKUSDT), 210 días de validación (6 ventanas de 35 días) y una vista diaria derivada de las mismas velas de 4h; el IC y el holdout tienen menos observaciones que en BTCUSDT. Los resultados excluyen funding y usan un half spread estimado de 1,0 bps; el apalancamiento quedó sin fijar en el perfil.

- La ronda de oro 37 a 44 usa un solo activo (XAUUSDc OTC CFD), un solo período de validación de 900 días (2024-03-15 a 2026-08-31) dominado por una tendencia alcista fuerte, y datos de un solo proveedor (Dukascopy XAUUSD 1m) en velas de 4h (la 38 en 1h).
- El volumen de oro es un proxy de actividad/ticks del feed OTC (`volume_ticks`), no volumen real negociado; las features de volumen y el VWAP ponderado pueden estar distorsionados. Los swaps diarios no se modelan; el spread es un half spread estimado de 0,5 bps + 0,5 bps de comisiones (1,0 bps por lado en órdenes de mercado).
- La cuenta simulada (22.484,66 USC = 224,85 USD) con contrato de 1,0 oz y lote mínimo 0,01 hace que el tope de concentración del 25% y el redondeo por lote dominen el tamaño: varias estrategias omitieron señales por lote mínimo (17 en la 43) y el riesgo efectivo por operación es menor que el 1% nominal.
- La selección de las estrategias 43 y 44 se hizo con simulaciones en el período pre-validación [2020-01-01, 2024-03-15) (dos tramos) antes de correr la validación; esa búsqueda no está contada en el DSR del motor y hace que sus DSR sean optimistas. El DSR del motor mezcla Sharpe nativos por barra de cadencias distintas (1h en la 38 y 4h en el resto).
- La ronda de ETHUSDT 45 a 48 usa las mismas 900 días de validación que las estrategias 17 a 28 sobre BTCUSDT, un activo con correlación horaria cercana a 0,8. El motor cuenta los trials por símbolo, así que sus DSR no descuentan esa búsqueda previa. Comisión cero y 1,0 bps de half spread son supuestos; el funding no se modela.
- La ronda EURUSDc 51 a 58 usa un solo activo (EURUSDc OTC CFD), un solo período de validación de 900 días (2024-03-15 a 2026-08-31), datos de un solo proveedor (Dukascopy EURUSD 1m) en velas de 1h y la cuenta de 22.484,66 USC = 224,85 USD.
- El volumen de EURUSDc es un proxy de actividad/ticks (`volume_ticks`) autorizado, no volumen real negociado; puede distorsionar las features de volumen (y la ATR de XAUUSDc en la 57 se calcula sobre barras de oro operadas con el mismo proxy). Los swaps diarios no se modelan y quedan excluidos; el spread es un half spread estimado de 0,25 bps + 0,25 bps de fees por lado (0,5 bps por lado en órdenes de mercado).
- La cuenta de 224,85 USD con contrato de 1000 EUR/lote y lote mínimo 0,01, junto con el tope de concentración del 25%, hace que el tamaño lo fije el tope (unas 0,05 lots, ~56 USD de notional) y que el riesgo efectivo por operación sea menor que el 1% nominal; no hubo señales omitidas por lote mínimo en las ocho estrategias.
- En la ronda EURUSDc los umbrales se fijaron con conteos de frecuencia en pre-validación [2022-09-01, 2024-03-15) sin leer retornos; los runs de ridge y los conteos no están contados en el DSR. La 57 tuvo un run de modelo fallido por NaN (corregido con `fill_nan(None)` antes del backtest; queda en `run_log/`). El holdout [2026-09-01, 2026-12-15) no se leyó.

- La ronda USTECc 59 a 66 usa un solo activo (USTECc OTC CFD), datos de un solo bróker (Exness, exportados de MT5) con volumen de ticks, y un half spread supuesto de 0,5 bps: MT5 solo guarda el spread desde 2026-09-29 (1,12 puntos constantes, ~0,38 bps), sin historia del spread de apertura ni de los días de noticias. Los objetivos se llenan al tocarse sin cola.
- Sus resultados usan stop estructural y objetivo 2R, no comparables uno a uno con las rondas 1 a 8 (stop y objetivo en ATR). El tope de concentración del 25% fija el tamaño en casi todas las operaciones, así que los retornos en porcentaje son pequeños.
- La emulación de barreras de las ocho estrategias de la ronda (que evita reentradas tras un stop o un objetivo) pone su break-even a 0,1 ATR más allá del cierre de la decisión y mide R desde ese cierre, no desde el fill; puede salir por señal antes que el break-even del motor. El motor no guarda los motivos de salida.
- Tres limitaciones del motor detectadas en la revisión: el control aleatorio rota la señal sobre todas las velas de la ventana (noche y horas cerradas incluidas), lo que favorece a reglas que solo operan la sesión de contado; el Deflated Sharpe mezcla Sharpe por barra de distintas cadencias (5m y 15m) sin convertirlos; y el drawdown máximo se mide dentro de cada ventana, así que no ve pérdidas que se acumulan durante varios meses (en la 59 las ventanas 9 a 14 perdieron ~3,6% seguidas frente a un drawdown reportado de 2,50%).
- Ocho estrategias comparten las mismas 60 ventanas de validación; los umbrales de 61 a 65 se ajustaron contando entradas antes de correr y la 61 cambió de cadencia (15m a 5m) por la misma razón: ese trabajo previo no está en el DSR del motor. El DSR cuenta por símbolo y mezcla backtests de 15m y 5m.
- La ronda SMC 67 a 74 reutiliza las mismas 60 ventanas que la 59 a 66: son 16 backtests sobre los mismos 1800 días (el DSR del motor los cuenta). Las definiciones de los conceptos SMC (swing, BOS, CHoCH, FVG, order block, pool de liquidez, rango de 1h) son una lectura causal posible entre muchas: cada definición alternativa sería otro trial. Dos reglas (67 y 71) se ajustaron antes de correr contando solo entradas. La 75 se propuso después de ver la ronda; lee US500c del mismo bróker, así que una divergencia de una vela puede ser desfase del feed y no flujo.


## Anexo D. Pendientes

- Medir el spread real del instrumento en el broker y repetir el barrido de costos; incluir funding o swaps.
- Dividir el PnL entre largos y cortos y hacer un control con la dirección invertida sobre los mismos disparos.
- Para las candidatas 20, 23 y 25: reparto largos/cortos, control con la dirección invertida y la regla congelada en datos nuevos con el número de trials declarado antes (ver Anexo B2).
- Probar la regla congelada en otro activo líquido (por ejemplo ETHUSDT, ya viable con velas de 1 minuto) o en meses nuevos, con el número de trials declarado de antemano.
- El holdout (46 días, unos 30 trades) solo se ofrecería con el pipeline congelado y si se pide; tiene muy poco poder estadístico.
- Para la ronda LINKUSDT 29 a 36: medir el spread real, modelar funding y revisar si la candidata 32 conserva su margen al 2x con costos medidos; sus features 4h+1d podrían probarse como label de barreras en una nueva versión pre-registrada.

- Para la ronda de oro: medir el spread real de XAUUSDc en MT5/Exness y repetir el barrido de costos; modelar swaps; repetir con volumen real (futuros COMEX u otro proveedor) si el usuario lo consigue; probar la 44 y la 40 congeladas en meses nuevos o en el holdout [2026-09-01, 2026-12-15) solo si el usuario lo pide con el pipeline congelado; revisar si el DSR del motor debe estandarizar los Sharpe nativos por cadencia; documentar y contar en un registro las búsquedas de entrenamiento.

- Para la ronda de ETHUSDT: la 47 congelada sobre BTCUSDT en los mismos días o sobre meses nuevos de ETHUSDT, con el número de trials declarado antes; su IC restringido a las filas de las 14:00 UTC; un barrido de costos que cobre también las salidas por objetivo y el funding de las liquidaciones de 16:00 y 00:00 UTC. ETHUSDT ya está descargado (1167 días) y sirve para re-testear congeladas las 20, 23 y 25 de BTC.
- Para la ronda EURUSDc: medir el spread real de EURUSDc en MT5/Exness y repetir el barrido de costos; modelar swaps; repetir con volumen real si aparece una fuente accesible; probar en una nueva versión pre-registrada si las reglas con bruto positivo (53, 58) sobreviven con costos menores o con filtros más selectivos, sin reutilizar estas ventanas para elegir umbrales; probar congeladas en meses nuevos o en el holdout [2026-09-01, 2026-12-15) solo si el usuario lo pide con el pipeline congelado; revisar si TRIX, KAMA y Vortex necesitan más de 8 intentos o si el 1h en EURUSD no tiene ventaja después de costos.

- Para la ronda USTECc: medir la distribución del spread de USTECc en la apertura de contado (el momento en que operan casi todas las reglas) y repetir el barrido de costos; para la candidata 65, revisar el reparto entre largos y cortos y entre la mañana y la tarde, hacer el control con la dirección invertida y probar la regla congelada en meses nuevos o en otro índice (por ejemplo US500) con el número de trials declarado de antemano; corregir antes su emulación de barreras (break-even a 0 desde el fill), registrar motivos de salida y correrla como v2 (trial 9). En el motor: control aleatorio limitado a la ventana de entrada de la sesión, DSR con todas las pruebas en una misma frecuencia, drawdown sobre la curva encadenada de ventanas y motivos de salida en el resultado. El holdout [2026-06-16, 2026-12-16) solo se ofrecería con el pipeline congelado y si se pide.
- Para la ronda SMC 67 a 74: para la candidata 68, los diagnósticos del [Anexo B7](#anexo-b7-revisión-independiente-de-la-candidata-68) (largos/cortos en R, solapamiento de ventanas ganadoras con la 65, dirección invertida, control aleatorio con reloj y número de trades iguales, DSR con 16 trials en una frecuencia, motivos de salida, IC por evento), sin cambiar parámetros sobre estas ventanas. En el motor: que el control aleatorio rote solo las entradas y deje que las barreras del camino rotado cierren la operación (sin reentradas), y que los tests comparen la emulación de barreras de cada estrategia con el simulador. La prueba de SMT con US500c ya se hizo (75, rechazada); US30c está disponible en el mismo MT5 si se quisiera otra lectura, que sería un trial nuevo sobre las mismas ventanas.
