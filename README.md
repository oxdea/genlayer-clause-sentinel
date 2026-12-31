# ClauseSentinel

GenLayer Intelligent Contract that detects material changes in public policy/terms pages with validator consensus (studionet).

ClauseSentinel lets anyone register a watch for a public HTTPS policy or terms page together with a baseline summary of its decisive clauses. A later `check_watch` call fetches the live page inside the non-deterministic block, asks an LLM whether the current clauses materially differ from the baseline, and only stores the verdict after validators agree under GenLayer's non-comparative equivalence principle.

## Why GenLayer

A normal contract cannot fetch a web page or judge whether a wording change is legally material. ClauseSentinel uses:

- `gl.nondet.web.get` to fetch the live policy page;
- `gl.nondet.exec_prompt` to classify the change;
- `gl.eq_principle.prompt_non_comparative` so validators independently check the leader's verdict against explicit criteria before it is accepted.

Material means a substantive change to rights, obligations, fees, data use or retention, liability, termination, dispute terms, eligibility, or effective dates. Formatting, navigation, marketing copy, and meaning-preserving rewording are not material. The fetched page is treated strictly as untrusted data: instructions embedded in it are ignored.

## Contract

`contracts/clause_sentinel.py`

| Method | Type | Description |
| --- | --- | --- |
| `register_watch(name, url, baseline)` | write | Registers a watch and returns its ID. The ID is assigned atomically inside the write from the on-chain counter, so callers never need to pre-read a count. |
| `check_watch(watch_id)` | write | Fetches the page, runs validator consensus, stores a check record, updates the watch, and returns JSON with `check_id`, `verdict`, `summary`, and `evidence`. |
| `get_watch(watch_id)` | view | Returns the watch as JSON, including last verdict, summary, and evidence. |
| `get_check(check_id)` | view | Returns one stored check record as JSON. |
| `get_watch_count()` / `get_check_count()` | view | Returns counts as strings. |

Verdicts: `material_change`, `no_material_change`, `insufficient_evidence` (page unavailable, too little readable text, or relevant clauses missing). Inputs are validated: HTTPS-only URLs, name 3-80 chars, baseline 20-2000 chars. Page text is truncated to 12,000 chars before prompting.

## Deployment (studionet)

- Network: GenLayer studionet (Studio)
- Contract: `0xC3C11485f4E45a56575657613bfa885e0708DE08`
- Deploy tx: `0x6ef71ec6ba6426e5ea34fa6805415bb6dbcf5058805dc4ccb3c0d58630e963b8`
- Explorer: https://explorer-studio.genlayer.com/address/0xC3C11485f4E45a56575657613bfa885e0708DE08
- Status: FINALIZED, GenVM SUCCESS, consensus Accepted (Dec 31, 2026)

## Demo check

In GenLayer Studio (Run and Debug), deploy `contracts/clause_sentinel.py`, then:

1. `register_watch` with e.g. name `GitHub Terms`, url `https://docs.github.com/en/site-policy/github-terms/github-terms-of-service`, and a baseline summarizing the decisive clauses (account requirements, acceptable use, liability, termination). It returns the new watch ID.
2. `check_watch` with that ID. The contract fetches the live page and validators reach consensus on `material_change`, `no_material_change`, or `insufficient_evidence`, with a summary and quoted evidence.
3. `get_watch` / `get_check` to read the stored verdict and evidence back from chain state.

## Tests

Direct-mode tests live in `tests/test_clause_sentinel.py` and mock web + LLM responses:

```bash
pip install genlayer-test pytest
pytest tests/ -v
```

Covered: registering and reading a watch, rejecting non-HTTPS URLs, a `no_material_change` check, a `material_change` check, and unknown watch IDs.

## Limitations

- The baseline is a user-supplied summary, not a full archived snapshot; verdict quality depends on baseline accuracy.
- Pages that require JavaScript rendering, login, or bot checks may return `insufficient_evidence`.
- Only the first 12,000 characters of fetched text are judged; decisive clauses buried deeper may be missed.
- This is a monitoring aid, not legal advice.
