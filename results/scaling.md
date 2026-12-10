| solver                   |   n_students | success_rate   |   mean_time_s |   mean_nodes |   mean_violations |
|:-------------------------|-------------:|:---------------|--------------:|-------------:|------------------:|
| Full (MRV+Degree+LCV+FC) |           50 | 100%           |         0.007 |           50 |               0   |
| Full (MRV+Degree+LCV+FC) |          100 | 100%           |         0.051 |          100 |               0   |
| Full (MRV+Degree+LCV+FC) |          150 | 100%           |         0.123 |          150 |               0   |
| Full (MRV+Degree+LCV+FC) |          300 | 100%           |         0.578 |          300 |               0   |
| MRV+Degree+LCV           |           50 | 100%           |         0.025 |           50 |               0   |
| MRV+Degree+LCV           |          100 | 100%           |         0.155 |          100 |               0   |
| MRV+Degree+LCV           |          150 | 100%           |         0.368 |          150 |               0   |
| MRV+Degree+LCV           |          300 | 100%           |         1.646 |          300 |               0   |
| Plain backtracking       |           50 | 40%            |         3.001 |       108393 |               2.2 |
| Plain backtracking       |          100 | 60%            |         2.005 |        13906 |               1.4 |
| Plain backtracking       |          150 | 60%            |         2.01  |        10626 |               0.4 |
| Plain backtracking       |          300 | 80%            |         1.056 |          768 |               1.2 |
| Min-Conflicts (restarts) |           50 | 100%           |         0.004 |           13 |               0   |
| Min-Conflicts (restarts) |          100 | 100%           |         0.017 |           21 |               0   |
| Min-Conflicts (restarts) |          150 | 100%           |         0.023 |           27 |               0   |
| Min-Conflicts (restarts) |          300 | 100%           |         0.06  |           55 |               0   |
| Simulated Annealing      |           50 | 100%           |         0.01  |          281 |               0   |
| Simulated Annealing      |          100 | 100%           |         0.016 |          450 |               0   |
| Simulated Annealing      |          150 | 100%           |         0.012 |          302 |               0   |
| Simulated Annealing      |          300 | 100%           |         0.026 |          680 |               0   |
| Random baseline          |           50 | 0%             |         0     |            0 |              22.8 |
| Random baseline          |          100 | 0%             |         0.001 |            0 |              42   |
| Random baseline          |          150 | 0%             |         0     |            0 |              53   |
| Random baseline          |          300 | 0%             |         0     |            0 |             115.8 |