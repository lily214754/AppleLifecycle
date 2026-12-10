| Method | FC | SS | ACC | Core coverage | Complete core answers | Core-contradicted answers |
|---|---|---|---|---|---|---|
| AgriGPT | 0.833 | 0.709 | 0.796 | 56.1% | 81 | 18 |
| GPT-5-mini | 0.595 | 0.647 | 0.611 | 51.3% | 69 | 32 |
| GPT-5-mini + Lifecycle KB | 0.847 | 0.709 | 0.806 | 62.1% | 98 | 4 |
| DeepSeek-V4-Pro | 0.640 | 0.682 | 0.652 | 56.0% | 77 | 25 |
| DeepSeek-V4-Pro + Lifecycle KB | 0.869 | 0.704 | 0.820 | 62.0% | 104 | 9 |
| Claude Opus 5.5 | 0.692 | 0.671 | 0.686 | 68.3% | 119 | 22 |
| Claude Opus 5.5 + Lifecycle KB | 0.904 | 0.722 | 0.850 | 65.5% | 110 | 7 |

| Δ with Lifecycle KB (same LLM) | ΔFC | ΔSS | ΔACC | Δcore coverage | Δcomplete | Δcontradicted | paired ΔACC (se) | questions better / worse |
|---|---|---|---|---|---|---|---|---|
| GPT-5-mini + Lifecycle KB − GPT-5-mini | +0.252 | +0.062 | +0.195 | +10.8% | +29 | -28 (-87.5%) | +0.195 (0.014) | 209 / 30 |
| DeepSeek-V4-Pro + Lifecycle KB − DeepSeek-V4-Pro | +0.230 | +0.021 | +0.167 | +6.0% | +27 | -16 (-64.0%) | +0.167 (0.011) | 222 / 17 |
| Claude Opus 5.5 + Lifecycle KB − Claude Opus 5.5 | +0.212 | +0.051 | +0.164 | -2.8% | -9 | -15 (-68.2%) | +0.164 (0.009) | 230 / 9 |
