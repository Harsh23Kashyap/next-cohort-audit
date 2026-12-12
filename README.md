# Next Cohort

A chronological capacity and tied-score audit following the released Aequitas Flow postprocessing into later cohorts. The primary comparison found no reliable improvement; the website makes the capacity drift, strong controls and exact finite tie alternatives inspectable.

- [Interactive audit](https://harsh23kashyap.github.io/next-cohort-audit/)
- [Findings](FINDINGS.md), [frozen protocol](PROTOCOL.md), [reading scope](PAPER_NOTES.md)
- [Original Aequitas Flow paper](https://jmlr.org/papers/v25/24-0677.html), pinned source b35e9d5fafc3844c6761f1f5b39f5f7669391425 (MIT; UPSTREAM_LICENSE.txt)
- Moro, Rita and Cortez (2014), [UCI Bank Marketing](https://doi.org/10.24432/C5K306), CC BY 4.0. Input CSV is unmodified; browser data are aggregate projections. Fonts retain their OFL notices.

Python 3.11, `pip install -r requirements.txt`. Saved-output checks: `python study/check.py`, `python study/check_source_replay.py`, `python study/check_summary.py`, `python study/check_fixtures.py`, `node study/check_browser.mjs`, `python check_release.py`. Checkers write reports; CI runs them in a disposable copy. Rebuild aggregate projection with `python study/project_site.py`. Serve `website/` with an ordinary static HTTP server.

The original run command `python study/run.py` refuses to overwrite first results. The initial analyzer failure is preserved. Use analyze_v2.py only for the documented reporting repair. See the protocol for the prospective primary and secondary comparisons. This application does not make real individual decisions or certify fairness. Manual accessibility and performance limits are recorded in the private publication evidence; no unperformed check is claimed.
