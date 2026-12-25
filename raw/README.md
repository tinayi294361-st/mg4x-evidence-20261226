# raw 原始证据清单

本目录收录 `MG4X-REPO-INTEGRITY-INCIDENT-001/raw/` 的原始只读采集输出。

- 共 17 个文件，其中 15 个已上传 GitHub 并逐字节校验一致（SHA-256 / git blob 与本地原件一致）。
- 未上传：`10_wave2_untracked_files_sha256.csv`（172,290 B）、`12_writer_session_evidence.md`（60,998 B），因体量原因保留在 aka 直链及完整证据 ZIP 中。
- `raw/07_recheck_0205_state.txt` 是 wave-1 复核；`raw/08`–`raw/11` 是 wave-2；`raw/14`、`raw/16` 为 02:13 / 02:17 追加观测。

| # | 文件 | 字节 | SHA-256 | GitHub |
|---|---|---:|---|---|
| 00 | `00_capture_meta.txt` | 314 | `32a039c357454482aee9f7a24ed02fc78ece73a84bd133cf59a6a9140b931afb` | 是 |
| 01 | `01_all_refs_0154.txt` | 11,639 | `0ed1e5a9d293701d02b582cde5398de08f7a8a8fc7646d33c80375258571ae6e` | 是 |
| 02 | `02_reflog_HEAD_raw.txt` | 7,853 | `7923de28c62d42f21bcb2555c51c9fd2e0b796c334cf7f37e2c96e0db8b62e11` | 是 |
| 03 | `03_commit_7a9fc0da_forensics.txt` | 2,012 | `59860cdfb932926a18302d1acda7c6290837e1a4155493739856988bbcd30f77` | 是 |
| 04 | `04_worktree_status_0155.txt` | 322 | `a18edecda293bc2cb5efb3737ed21bfd35a4c9c7b08c7819a2e272de35c9fa7a` | 是 |
| 05 | `05_commit_3470727c_forensics.txt` | 5,524 | `d70197cb046ef901782b87918c331e2d3763947653134ed6497864e49e418e13` | 是 |
| 06 | `06_7a9fc0da_patch_and_chain.txt` | 3,709 | `11f6bbb770f2048a25c607309a6f800eb48575840d3ccce59d2d17537594b6d1` | 是 |
| 07 | `07_recheck_0205_state.txt` | 14,638 | `02a79880e3b7ebf804acd8eade0182e18680b659f65db6efb1be8d305863cff0` | 是 |
| 08 | `08_wave2_state_0205.txt` | 5,505 | `d1ed3e6b0e13102662913b66016b0542355a56e8ac54799f36a8ff1d58d8e0d5` | 是 |
| 09 | `09_untracked_aggregates.json` | 2,919 | `86c6a0fecc3f2334c7f6d3e61467f7e226b1edfb06644059811e96443910d716` | 是 |
| 10 | `10_wave2_untracked_files_sha256.csv` | 172,290 | `90b069a4ab1efa7dfc63b1afb637924821a7af2a62e641bd8e30360b96ca0cf2` | 否（aka / ZIP） |
| 11 | `11_wave2_inventory.txt` | 3,112 | `1bfd4b79a6071ac2cd14521e1e64b6afd02ba4b2a696815595e32d14beacf74d` | 是 |
| 12 | `12_writer_session_evidence.md` | 60,998 | `184f5e69393aa687395f57e60318ef049166c4ee95b1aa2e53db99351a89f7e6` | 否（aka / ZIP） |
| 13 | `13_e0_observation_extract.md` | 3,417 | `3766a513acf244c21441d24d75a1b3b21ecc9f6c573b0c6c3c615f42254da2c0` | 是 |
| 14 | `14_final_state_0213.txt` | 4,679 | `bd6ae810b6011c38893de7c4ffb32d70a5d8c65fc3e2fc6909d4e36ca851df7c` | 是 |
| 15 | `15_writer_session_tail_L467_484.md` | 2,665 | `0603ebee216775fbf29df32218dd91047fe493b030f28485fcac82c3246eb197` | 是 |
| 16 | `16_post_cutoff_state_0217.txt` | 6,918 | `fc24997c89304755e8c3ae72936414d7bb499f46c77fa0f46e321e1f5cb173b4` | 是 |

大文件入口：
- 原始 `UNTRACKED_FILE_SHA256.csv`：<https://aka.doubaocdn.com/s/PcGw9l6aTu>
- 完整证据包 ZIP：<https://aka.doubaocdn.com/s/5xasSQDO9J>
- 合并全文 Markdown：<https://aka.doubaocdn.com/s/8S0p3bNIRF>
