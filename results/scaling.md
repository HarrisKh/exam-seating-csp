| solver                   |   n_students | success_rate   |   mean_time_s |   mean_nodes |   mean_violations |
|:-------------------------|-------------:|:---------------|--------------:|-------------:|------------------:|
| Full (MRV+Degree+LCV+FC) |           50 | 100%           |         0.007 |           50 |               0   |
| Full (MRV+Degree+LCV+FC) |          100 | 100%           |         0.052 |          100 |               0   |
| Full (MRV+Degree+LCV+FC) |          150 | 100%           |         0.12  |          150 |               0   |
| Full (MRV+Degree+LCV+FC) |          300 | 100%           |         0.594 |          300 |               0   |
| MRV+Degree+LCV           |           50 | 100%           |         0.015 |           50 |               0   |
| MRV+Degree+LCV           |          100 | 100%           |         0.132 |          100 |               0   |
| MRV+Degree+LCV           |          150 | 100%           |         0.287 |          150 |               0   |
| MRV+Degree+LCV           |          300 | 100%           |         1.375 |          300 |               0   |
| Plain backtracking       |           50 | 40%            |         3     |        71770 |               2.2 |
| Plain backtracking       |          100 | 60%            |         2.005 |        23597 |               1.4 |
| Plain backtracking       |          150 | 60%            |         2.007 |        12319 |               0.4 |
| Plain backtracking       |          300 | 80%            |         1.051 |          901 |               1.2 |
| Random baseline          |           50 | 0%             |         0     |            0 |              22.8 |
| Random baseline          |          100 | 0%             |         0     |            0 |              42   |
| Random baseline          |          150 | 0%             |         0     |            0 |              53   |
| Random baseline          |          300 | 0%             |         0     |            0 |             115.8 |