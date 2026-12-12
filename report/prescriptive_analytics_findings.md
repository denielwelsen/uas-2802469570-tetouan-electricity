# Step 4.3 — Prescriptive Analytics

## Decision rule

A forecasted value is flagged for prioritized monitoring when predicted consumption at t+60 minutes exceeds the zone-specific 90th percentile of the training-period target distribution. Thresholds are calculated using training data only; validation and test data are not used to set them. The threshold is a historical statistical reference, not a physical network-capacity limit.

## Zone-specific thresholds and test evaluation

| Zone | Training P90 threshold | Predicted alerts | Alert rate | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| Zone 1 | 42,856.92 | 240 | 3.05% | 94.58% | 82.85% |
| Zone 2 | 27,404.51 | 1,582 | 20.12% | 95.01% | 90.54% |
| Zone 3 | 27,824.44 | 285 | 3.63% | 87.72% | 86.21% |

## Monitoring workload on the held-out test period

The test set contains 7,861 forecast timestamps. At least one zone is flagged at 1,773 timestamps (22.55%). Two or more zones are flagged simultaneously at 245 timestamps, and all three zones are flagged at 89 timestamps.

These are flagged forecast time points, not counts of distinct incidents or confirmed outages. Adjacent alerts may refer to the same prolonged high-demand episode.

## What-if threshold scenarios

The 85th, 90th, and 95th percentiles are compared using thresholds estimated from training data. A lower threshold generally increases alert workload and can capture more high-demand observations; a higher threshold reduces alerts but can miss more events. The 90th percentile is retained as the common default policy for this project because it provides a consistent historical-tail rule across the three zones. Scenario results are for retrospective comparison, not threshold optimization on the test set.

![Threshold scenario comparison](figures/prescriptive_threshold_scenario_comparison.png)

## Potential distribution shift

The share of actual test observations above the training-derived P90 differs substantially by zone. Therefore, the threshold should not be interpreted as maintaining a fixed 10% alert rate in future periods. The observed differences suggest a possible change in consumption distribution over time and support periodic recalibration using newly available historical data.

| Zone | Training | Validation | Testing |
|---|---:|---:|---:|
| Zone 1 | 9.99% | 9.93% | 3.49% |
| Zone 2 | 10.00% | 10.10% | 21.12% |
| Zone 3 | 10.00% | 1.85% | 3.69% |

![Threshold stability](figures/prescriptive_threshold_stability.png)

## Recommended operational actions

| Zone | Recommendation |
|---|---|
| Zone 1 | Maintain routine monitoring; prioritize a targeted check when the 60-minute forecast exceeds the threshold. |
| Zone 2 | Assign the highest monitoring attention and review the demand trend frequently when the forecast exceeds the threshold. |
| Zone 3 | Use threshold alerts for focused monitoring and confirm with the latest observed consumption before escalating. |

## Assumptions and limitations

1. The 90th-percentile threshold is calculated separately for each zone from training-period target values only. 2. A flag means the forecast exceeds a historical statistical threshold; it does not establish that network capacity will be exceeded. 3. The dataset does not contain grid capacity, outage, operational cost, or intervention-effect data. Therefore, this analysis quantifies alert workload and the ability to identify high-consumption observations, but it cannot quantify avoided outages, cost savings, or optimal electricity allocation. 4. Results are evaluated retrospectively on the held-out test set. Production use would require monitoring of forecast errors and periodic threshold/model recalibration.