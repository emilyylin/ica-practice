# CodeSignal ICA Practice Pack (Python)

Five 4-level progressive problems modeled on reported CodeSignal Industry Coding Assessments. Each is set to the hard end of what candidates report, and together they cover every common pattern: CRUD, sorting with tie-breaks, TTL, scheduled events, quotas, merges, backup/restore and look-back history.

| # | Problem | Hardest part | Reported at |
|---|---------|--------------|-------------|
| 1 | `01_in_memory_db` | L4: restore with TTL recalculation + `get_value_at` across restores | eBay, Anthropic, Trade Desk, Meta |
| 2 | `02_cloud_storage` | L4: per-user restore that skips names owned by others | Airbnb, CloudKitchens, Ramp |
| 3 | `03_banking` | L3–4: lazy cashback processing + historical balance through merges | Airbnb, Dropbox, Meta, eBay, Klaviyo |
| 4 | `04_task_manager` | L3–4: half-open expiry, quota counts only active assignments | Airbnb (2026), Meta |
| 5 | `05_file_system` | L3–4: implicit directories, move rollback, per-path versioning | Airbnb, Ramp |

## How to practice (simulate the real thing)

1. Set a **90-minute timer** per problem.
2. Open `problem.md`. **Read only Level 1** (there's blank space between levels).
3. Implement in `solution.py`, then from inside the problem folder run:
   ```bash
   python -m unittest tests.TestLevel1 -v
   ```
4. Only when L1 is green, read Level 2 and run `tests.TestLevel2`. Keep running earlier levels too:
   ```bash
   python -m unittest tests -v          # all levels
   ```
5. Afterwards, note where you lost time, then re-check against `python/codesignal-ica.md` (Edge-Case Checklist).

Targets: L1 ≤ 15 min, L2 ≤ 20, L3 ≤ 30, L4 with the remaining time. 3 levels in 90 min is a solid score. All 4 on #1 or #3 means you're ready.

## Rules baked into every problem
* `timestamp` is the first argument of every method and strictly increases between calls.
* Return values matter exactly (`None` vs `False` vs `[]`). Check the return hint in `solution.py`.
* Tests call methods positionally, so you can rename parameters.

## Sources (problem descriptions these are modeled on)
* eBay ICA in-memory DB levels: https://leetcode.com/discuss/post/7316549/ebay-codesignal-oa-industry-coding-asses-8qbn/
* In-memory DB with TTL + backup: https://prachub.com/coding-questions/implement-an-in-memory-database-with-ttl-and-backup
* Airbnb cloud storage OA: https://prachub.com/interview-questions/design-a-multi-level-in-memory-cloud-storage-service
* CloudKitchens cloud storage levels: https://prachub.com/interview-experiences/cloudkitchens-software-engineer-interview-experience-in-memory-cloud-storage-coding-question
* Dropbox banking OA: https://leetcode.com/discuss/interview-experience/5121903/
* Airbnb banking OA: https://prachub.com/interview-experiences/airbnb-software-engineer-interview-experience-a-four-level-banking-system-online-assessment
* Airbnb task management OA: https://prachub.com/interview-experiences/airbnb-software-engineer-interview-experience-auto-sent-codesignal-oa-with-a-four-level-task-management-system
* Ramp in-memory cloud storage (paths): https://dev.to/net_programhelp_e160eef28/ramp-oa-experience-sharing-full-4-level-codesignal-breakdown-320g
