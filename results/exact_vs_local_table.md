| setting   | solver                             | success_rate   |   mean_time_s |   mean_violations |   mean_nodes |
|:----------|:-----------------------------------|:---------------|--------------:|------------------:|-------------:|
| 4-nbr     | Random baseline                    | 0.0%           |        0.0002 |             49.45 |            0 |
| 4-nbr     | Plain backtracking                 | 60.0%          |        2.0079 |              1.3  |        18910 |
| 4-nbr     | Full backtracking (MRV+Deg+LCV+FC) | 100.0%         |        0.108  |              0    |          150 |
| 4-nbr     | Min-Conflicts (restarts)           | 100.0%         |        0.0212 |              0    |           25 |
| 4-nbr     | Simulated Annealing                | 100.0%         |        0.009  |              0    |          321 |
| 8-nbr     | Random baseline                    | 0.0%           |        0.0001 |             51.65 |            0 |
| 8-nbr     | Plain backtracking                 | 45.0%          |        2.7536 |              3.7  |        23206 |
| 8-nbr     | Full backtracking (MRV+Deg+LCV+FC) | 100.0%         |        0.0946 |              0    |          150 |
| 8-nbr     | Min-Conflicts (restarts)           | 100.0%         |        0.016  |              0    |           28 |
| 8-nbr     | Simulated Annealing                | 100.0%         |        0.0189 |              0    |          720 |