# Comparative Benchmark Results — Firebase Firestore vs. Amazon DynamoDB (3-Run Mean ± SD)

| Operation | Database | Ops/Run | Wall Time (s) | Throughput (ops/s) | Mean Lat. (ms) | p95 Lat. (ms) | p99 Lat. (ms) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `bulk_insert` | Amazon DynamoDB | 100,000 | 30.67 ± 3.72 | 3,293.13 ± 401.02 | 61.203 ± 7.436 | 102.430 ± 18.660 | 132.466 ± 29.060 |
| `bulk_insert` | Firebase Firestore | 100,000 | 21.23 ± 0.81 | 4,715.75 ± 179.35 | 673.828 ± 25.763 | 1006.192 ± 89.793 | 1406.177 ± 479.553 |
| `read_by_key` | Amazon DynamoDB | 5,000 | 8.71 ± 1.49 | 584.39 ± 90.89 | 1.736 ± 0.296 | 2.670 ± 0.581 | 3.643 ± 0.542 |
| `read_by_key` | Firebase Firestore | 5,000 | 8.05 ± 1.11 | 629.18 ± 88.88 | 1.602 ± 0.221 | 2.380 ± 0.399 | 2.949 ± 0.706 |
| `filter_query` | Amazon DynamoDB | 200 | 3.28 ± 0.24 | 61.11 ± 4.54 | 16.392 ± 1.176 | 18.187 ± 1.838 | 24.752 ± 8.376 |
| `filter_query` | Firebase Firestore | 200 | 250.12 ± 12.77 | 0.80 ± 0.04 | 1250.476 ± 63.823 | 1361.882 ± 41.476 | 1458.929 ± 94.673 |
| `aggregation_count` | Amazon DynamoDB | 50 | 193.91 ± 13.30 | 0.26 ± 0.02 | 3878.102 ± 265.926 | 13642.996 ± 577.436 | 13901.817 ± 673.402 |
| `aggregation_count` | Firebase Firestore | 50 | 60.55 ± 5.07 | 0.83 ± 0.07 | 1210.790 ± 101.416 | 1355.432 ± 202.857 | 1400.393 ± 204.590 |
| `partial_update` | Amazon DynamoDB | 5,000 | 9.69 ± 1.59 | 526.21 ± 91.35 | 1.932 ± 0.317 | 2.684 ± 0.484 | 3.342 ± 0.724 |
| `partial_update` | Firebase Firestore | 5,000 | 6.96 ± 1.78 | 746.57 ± 167.97 | 1.389 ± 0.354 | 2.076 ± 0.641 | 2.587 ± 0.735 |
