# Ringkasan Benchmark v2

## Ringkasan operasi (mean dan SD antar-blok)

| operasi | varian | blok | ops_s | ops_s_sd | mean_ms | mean_ms_sd | p50_ms | p50_ms_sd | p95_ms | p95_ms_sd | p99_ms | p99_ms_sd | wall_s | wall_s_sd |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| aggregation_count | ddb_all | 5 | 0.386 | 0.031 | 2600.222 | 226.86 | 316.861 | 22.732 | 12030.876 | 1014.337 | 12763.685 | 1313.198 | 101.409 | 8.848 |
| aggregation_count | ddb_keys | 5 | 0.366 | 0.038 | 2765.858 | 289.409 | 376.684 | 104.096 | 12710.16 | 1183.995 | 13537.297 | 1470.243 | 107.869 | 11.287 |
| aggregation_count | fs_400 | 5 | 0.878 | 0.089 | 1150.614 | 120.617 | 1128.953 | 99.066 | 1274.073 | 220.557 | 1311.327 | 218.069 | 44.874 | 4.704 |
| bulk_insert | ddb_all | 5 | 3977.334 | 326.029 | 50.471 | 4.627 | 49.221 | 4.229 | 77.581 | 8.0 | 89.812 | 10.693 | 25.294 | 2.315 |
| bulk_insert | ddb_keys | 5 | 3851.068 | 394.874 | 52.273 | 5.647 | 50.861 | 5.366 | 81.121 | 10.099 | 95.087 | 14.022 | 26.199 | 2.83 |
| bulk_insert | ddb_nogsi | 5 | 4276.636 | 322.26 | 46.869 | 3.651 | 44.813 | 3.023 | 75.375 | 7.715 | 88.953 | 12.055 | 23.493 | 1.836 |
| bulk_insert | fs_25 | 5 | 4511.012 | 344.366 | 44.424 | 3.492 | 39.722 | 3.944 | 79.484 | 4.862 | 119.038 | 5.95 | 22.275 | 1.752 |
| bulk_insert | fs_400 | 5 | 4968.834 | 525.462 | 644.062 | 71.676 | 620.776 | 69.064 | 949.358 | 125.078 | 1118.703 | 114.924 | 20.317 | 2.271 |
| filter_query | ddb_all | 5 | 66.958 | 5.121 | 15.008 | 1.233 | 14.104 | 1.207 | 16.819 | 1.651 | 33.146 | 2.438 | 0.751 | 0.062 |
| filter_query | fs_400 | 5 | 0.858 | 0.058 | 1168.948 | 84.491 | 1156.307 | 83.653 | 1249.25 | 105.63 | 1317.929 | 91.84 | 58.448 | 4.225 |
| partial_update | ddb_all | 5 | 569.748 | 72.947 | 1.778 | 0.236 | 1.669 | 0.208 | 2.602 | 0.502 | 3.249 | 0.771 | 8.897 | 1.18 |
| partial_update | fs_400 | 5 | 668.962 | 132.088 | 1.549 | 0.355 | 1.481 | 0.331 | 2.264 | 0.631 | 2.852 | 1.005 | 7.753 | 1.777 |
| read_by_key | ddb_all | 5 | 737.476 | 91.394 | 1.375 | 0.202 | 1.297 | 0.203 | 1.928 | 0.326 | 2.388 | 0.404 | 6.88 | 1.009 |
| read_by_key | fs_400 | 5 | 663.59 | 74.495 | 1.522 | 0.19 | 1.445 | 0.17 | 2.15 | 0.382 | 2.703 | 0.619 | 7.62 | 0.951 |

## Rasio berpasangan dengan CI 95%

| perbandingan | rasio_waktu | rasio | ci95_bawah | ci95_atas | simpulan |
| --- | --- | --- | --- | --- | --- |
| Bulk insert: konfigurasi awal | DynamoDB (GSI ALL) / Firestore (batch 400) | 1.247 | 1.16 | 1.341 | Firestore (batch 400) lebih cepat |
| Bulk insert: batch sama (25), DynamoDB dengan GSI ALL | DynamoDB (GSI ALL) / Firestore (batch 25) | 1.135 | 1.063 | 1.211 | Firestore (batch 25) lebih cepat |
| Bulk insert: batch sama (25), DynamoDB tanpa GSI | DynamoDB (tanpa GSI) / Firestore (batch 25) | 1.055 | 1.043 | 1.066 | Firestore (batch 25) lebih cepat |
| Bulk insert: biaya GSI ALL | DynamoDB (GSI ALL) / DynamoDB (tanpa GSI) | 1.076 | 1.012 | 1.144 | DynamoDB (tanpa GSI) lebih cepat |
| Bulk insert: efek batch 25 vs 400 di Firestore | Firestore (batch 25) / Firestore (batch 400) | 1.099 | 1.055 | 1.145 | Firestore (batch 400) lebih cepat |
| Read by key | DynamoDB (GSI ALL) / Firestore (batch 400) | 0.901 | 0.839 | 0.969 | DynamoDB (GSI ALL) lebih cepat |
| Partial update | DynamoDB (GSI ALL) / Firestore (batch 400) | 1.162 | 0.865 | 1.56 | tidak meyakinkan (CI memuat 1) |
| Filter query | DynamoDB (GSI ALL) / Firestore (batch 400) | 0.013 | 0.013 | 0.013 | DynamoDB (GSI ALL) lebih cepat |
| COUNT: GSI ALL vs KEYS_ONLY | DynamoDB (GSI ALL) / DynamoDB (GSI KEYS_ONLY) | 0.941 | 0.855 | 1.036 | tidak meyakinkan (CI memuat 1) |

## COUNT per kategori (ms)

| category | documents | ddb_all | ddb_keys | fs_400 |
| --- | --- | --- | --- | --- |
| cs.NE | 658 | 21.7 | 22.3 | 1168.0 |
| cs.DB | 801 | 29.2 | 31.8 | 1135.6 |
| cs.IR | 2049 | 125.7 | 138.1 | 1093.0 |
| cs.DC | 2068 | 123.3 | 136.1 | 1129.9 |
| stat.ML | 2468 | 167.9 | 179.2 | 1115.7 |
| cs.HC | 2749 | 203.4 | 223.3 | 1108.9 |
| cs.SE | 3560 | 316.9 | 361.0 | 1126.2 |
| cs.CR | 5432 | 690.5 | 764.7 | 1104.9 |
| cs.RO | 9381 | 2003.8 | 2103.5 | 1135.5 |
| cs.CL | 13017 | 3756.1 | 4035.7 | 1127.4 |
| cs.AI | 13674 | 4117.4 | 4321.5 | 1185.2 |
| cs.CV | 20625 | 9503.4 | 10145.3 | 1183.2 |
| cs.LG | 23518 | 12200.9 | 13086.6 | 1143.9 |

## Penyimpanan data + indeks (hasil hitung)

| konfigurasi | data_MiB | indeks_MiB | total_MiB |
| --- | --- | --- | --- |
| Firestore, indeks otomatis bawaan | 279.0 | 755.0 | 1034.0 |
| Firestore, 3 field besar dikecualikan | 279.0 | 217.6 | 496.6 |
| DynamoDB, GSI ALL | 281.4 | 281.4 | 562.8 |
| DynamoDB, GSI KEYS_ONLY | 281.4 | 15.9 | 297.3 |

## Memori puncak container (cgroup memory.peak)

| varian | blok | peak_GiB | sd |
| --- | --- | --- | --- |
| ddb_all | 5 | 2.695 | 0.172 |
| ddb_keys | 5 | 2.638 | 0.162 |
| ddb_nogsi | 5 | 0.986 | 0.006 |
| fs_25 | 5 | 1.234 | 0.069 |
| fs_400 | 5 | 1.562 | 0.161 |

## Pemeriksaan kebenaran

| blok | id_filter_identik | count_benar_ddb | count_benar_fs | read_ddb | read_fs |
| --- | --- | --- | --- | --- | --- |
| 1 | True | True | True | 5000 | 5000 |
| 2 | True | True | True | 5000 | 5000 |
| 3 | True | True | True | 5000 | 5000 |
| 4 | True | True | True | 5000 | 5000 |
| 5 | True | True | True | 5000 | 5000 |
