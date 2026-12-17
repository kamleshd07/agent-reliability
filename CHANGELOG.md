# Changelog

All notable changes to this project are documented here. Format loosely
follows [Keep a Changelog](https://keepachangelog.com/); versioning
follows [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## [Unreleased]

### Added (Experimental, optional, opt-in): producer-approved step names

- `instrument(..., step_names=...)`: an explicit allow-list of chain, graph-node and agent step names. A step is exported with its
  framework-reported name (the chain-start callback's `name`) only when that exact, grammar-valid name is approved; the default is
  unchanged (every step anonymous). Uses the existing nullable `component_name` of an `other` step: no wire, schema or field change,
  historical unnamed steps keep working, tool and model spans are unchanged. Tags, metadata, constructor data and unapproved names are
  never read or exported. The local `ExecutionSummary` now groups steps by their approved name. Documented in
  `docs/AUTOMATIC_INSTRUMENTATION.md` ("Naming steps (opt-in)"); the privacy statements that said node names are never exported now say
  "unapproved".

### Added (Experimental, optional): P25 handoff event emitter

- `agent_reliability.experimental.handoff`: opt-in, bounded, failure-isolated emitter of content-free handoff events for the platform's `POST /api/v1/handoff-events` (schema_version 1). Disabled by default (nothing sent, no thread), no new dependency, not exported from the stable namespace. See [docs/HANDOFF_EMITTER.md](docs/HANDOFF_EMITTER.md).

## [1.4.1]

A backward-compatible patch: no stable API, wire contract or dependency changed, and nothing new is required of callers or of the platform.

### Fixed (Experimental): refused execution uploads are no longer silent

- `ExecutionHTTPExporter`: a `403` from the execution, classification or model-usage endpoint now logs one `WARNING` per endpoint per process (not per event), for example
  `step trace upload refused (403): credential lacks execution:ingest. Re-issue a credential in the portal.` The scope comes from `error.missing_scope` in the response when
  the platform sends it (only a plain `word:word` code is accepted) and is otherwise inferred from the endpoint. Credentials, payloads and response bodies are never logged.
- `ExecutionDeliveryStatus.refused_scope`: a tuple of the distinct scopes a `403` reported as missing, in first-seen order; empty by default. The field is new and defaulted, so existing code that reads or builds the status is unaffected.

## [1.4.0]

A backward-compatible minor release under [docs/VERSIONING.md](docs/VERSIONING.md). The release date is the upload
date shown by the package index and the GitHub release, and is not stated here until publication. Everything new is
Experimental, optional or documentation/tooling only: no stable API, wire contract or mandatory runtime dependency
changed (`dependencies = []`), and nothing is sent anywhere unless an exporter is passed. Migration, limitations and
rollback to 1.3.0: [docs/RELEASE_NOTES_1_4.md](docs/RELEASE_NOTES_1_4.md).

### Changed (Experimental): trailing newline no longer matches an anchored schema pattern

- The internal schema validator used only by `agent_reliability.experimental.judge.calibration.load_cases` (calibration-case files),
  the calibration report self-check and the new `agent_reliability.experimental.calibration` file formats now follows ECMA-262:
  a value that ends in a single newline does not match a pattern ending in `$`. In 1.3.0 such a value (for example the
  identifier `"a01\n"`) was accepted. Every other pattern verdict is identical to 1.3.0 (differential check over all bundled
  schema patterns). Only callers who passed identifiers with a trailing newline through those Experimental entry points are
  affected; the fix is to remove the newline. `tests/unit/experimental_judge/test_validator_compat_1_3_0.py` pins this.

### Added (docs and tooling only): relevance calibration round 1 readiness

- `scripts/p29_relevance_round.py` verifies a private relevance package (complete, blinded, reproducible, not leaked into a repository) and builds minimum-access labeller folders; `scripts/p29_human_calibration.py` gained `--items-file`/`--dimensions` for a relevance-only round and reports `dimension_not_applicable` (labelling only) separately: it is excluded from datasets, agreement statistics and class counts and never mapped to UNKNOWN. This also applies to the existing groundedness dimension: items both labellers judge not applicable no longer merge as UNKNOWN.
- Adjudicator instructions, a declaration template, an owner checklist and the known judge concerns. No labels, no human agreement, no judge run, no SDK API or behaviour change.

### Added (docs and tooling only): P29 human-labelling and different-model calibration preparation

- `docs/p29-calibration/human-calibration/`: blind labelling sheet, labeller instructions, adjudication protocol, calibration procedure with
  sample-size arithmetic, hash-pinned PROPOSED thresholds, and a status page. `scripts/p29_human_calibration.py` (stdlib) exports, validates,
  measures agreement (percent, Cohen's kappa with CIs) and merges adjudicated labels into the reference dataset format, refusing placeholder or incomplete input.
- No human evaluation has been performed and no label or result is included. No API, behaviour, dependency or wire change.

### Added (Experimental): LangChain execution observability export (P30)

- `agent_reliability.adapters.http_execution_exporter.ExecutionHTTPExporter`: bounded, failure-isolated, idempotent delivery of
  content-free execution facts (steps, tool outcomes, declared tool/action classes, provider-reported token counts) to the platform's
  existing execution-structure, classification and model-usage endpoints. `instrument(..., exporter=, tool_classes=, tool_actions=)`.
- `ExecutionTrace.summary()`; tool terminal events carry a closed `outcome` derived from the exception type only.
- The `langchain` extra now accepts `langchain-core>=1.0,<2` (tested 1.0.0, 1.2.31, 1.6.13, 1.7.6); 0.x and 2.x are refused at setup.
- `examples/langchain_agent_observability.py` (real `create_agent` agent, offline by default); docs in `docs/AUTOMATIC_INSTRUMENTATION.md`.
- No stable API, wire contract, dependency, evaluation semantic or default changed; nothing is sent unless an exporter is passed.

### Added (Experimental): semantic evaluation facade and answer-relevance rubric

- `agent_reliability.experimental.judge.SemanticChecks` / `SemanticScope` / `SemanticVerdict`: one-call groundedness, relevance, correctness,
  requirements and completion checks over the existing judge machinery. A verdict separates determinate, unknown, evaluator failure and skipped;
  an evaluator failure is never a FAIL; no model verdict is authoritative. No wire member, dependency or network/environment access added.
- New `JudgeDimension.ANSWER_RELEVANCE` and reference rubric `judge-answer-relevance` (uncalibrated); calibration schemas accept the new dimension.
- `docs/SEMANTIC_EVALUATION.md`, `examples/semantic_quickstart.py`, `examples/semantic_shopping_evaluation/` (real local-model agent, 53-case golden set,
  measured agreement, false positives/negatives, UNKNOWN behaviour, latency and tokens).

### Added (example): offline support-agent reliability evaluation

- `examples/support_agent_evaluation/`: a deterministic, offline, synthetic evaluation of a tool-using
  support agent (two versions, 38 labelled cases, committed expected reports) using only stable
  APIs: `AgentReliability.run`, `EvaluatorRunner`, the built-in evaluators, `evaluate_reliability`,
  `report_to_dict`. It shows SLIs, SLOs, error-budget consumption, silent failures versus ordinary
  logs, a v1 -> v2 regression comparison, evaluator false positives/negatives against an independent
  oracle, and the SDK refusing to mix two evaluator versions. Tests: `tests/unit/examples/`.
  No SDK source, public API, dependency or wire contract changed. It is synthetic validation, not
  evidence about real users.

### Added (experimental): judge calibration and evidence admission (P29, Session 4)

- New Experimental namespace `agent_reliability.experimental.calibration` (stdlib only; no network; no
  provider calls of its own): versioned reference datasets with train/calibration/held-out splits, leakage and
  provenance checks; calibration metrics with explicit undefined values, exact and Wilson intervals,
  coverage, abstention, F1, FPR/FNR (conditional and effective); repeatability and judge-disagreement analysis;
  a judge fingerprint derived from the bound evaluator; a caller-supplied calibration policy and a status
  (`calibrated`, `uncalibrated`, `insufficient_reference_evidence`, `calibration_expired`, `incompatible`, plus `demonstration`, which is never admissible);
  deterministic drift indicators; JSON Schemas for the file formats. "Calibrated" means "meets the caller's
  policy on a named held-out dataset for this configuration at that time", never production accuracy.
  See [docs/p29-calibration](docs/p29-calibration/README.md).
- `agent_reliability.experimental.judge`: additive only. A calibration-agnostic admission hook on
  `IndicatorBinding` (`admission=`, `EvidenceAdmission`, `AdmissionVerdict`, `UNGATED`), the disposition
  `SKIPPED_BY_ADMISSION` and report kind `skipped_admission`, coverage counters `admission_skipped`,
  `ungated_model_backed` and `explicitly_ungated`, a read-only `behaviour` property and `template_digest()`, and
  `wilson_interval` exported. **Default behaviour is unchanged**: a binding without `admission=` records
  judge outcomes exactly as before and they are uncalibrated unless the application proves otherwise.
- The shared stdlib JSON-Schema validator used by the experimental judge schemas now treats a trailing newline as not matching an anchored `$` pattern (as ECMA-262 validators do); a value ending in a newline that was previously accepted is now rejected.
- No stable API, wire contract, evaluator identity or measurement-health semantics changed.

### Added (experimental)

- Opt-in LangChain Core Runnable instrumentation through the optional `langchain`
  extra (tested 1.6.13): bounded local run/tool/model/step traces, explicit token
  availability, sync/async and enable/disable lifecycle. No raw content capture,
  automatic outcome evaluation, cost calculation or new HTTP schema/export path.
  Existing stable APIs and zero mandatory runtime dependencies are unchanged.
  See [automatic instrumentation](docs/AUTOMATIC_INSTRUMENTATION.md).

## [1.3.0]

A backward-compatible minor release under [docs/VERSIONING.md](docs/VERSIONING.md): an
optional HTTP evidence exporter and an experimental model-backed evaluator adapter. The
publication date is the upload date shown by the package index and the GitHub release. The
`1.3.0rc1` pre-release is superseded by this release; its published files are unchanged. The core installation still has no
runtime dependencies, and existing stable public APIs, reliability/SLO semantics and the
`EventSink` contract are unchanged. See [docs/RELEASE_NOTES_1_3.md](docs/RELEASE_NOTES_1_3.md)
for migration and rollback guidance and [docs/HTTP_EXPORTER.md](docs/HTTP_EXPORTER.md) for
the exporter.

### Added (experimental)

- `agent_reliability.experimental.judge`: an EXPERIMENTAL adapter for model-backed (LLM-judge)
  evaluators that call a provider you supply. Raw judged content stays on your side:
  only typed members (outcome, reason code, provenance, failure class, health) reach the
  exporter; no new wire field and no new core dependency. Reference rubrics are uncalibrated
  examples; no accuracy or calibration claim is made. It may change in a minor release with
  release notes (see the Experimental policy in docs/VERSIONING.md).

### Added

- Optional `agent-reliability[http]` extra (`httpx>=0.28.1,<0.29`) and the
  `agent_reliability.adapters.http_event_sink` module with `HTTPEventSink`
  (thread-safe, two daemon delivery workers) and `AsyncHTTPEventSink`. Both export
  evidence to one complete platform POST URL using a machine credential obtained
  from a caller-supplied provider, always as wire schema version 2 with the asserted
  producer identity and a canonical digest that preserves the schema-v1 bytes.
- Delivery and diagnostics types: `DeliveryStatusSnapshot`, `DeliveryDisposition`,
  `DeliveryRecordStatus`, `ConfigurationError`, `ConfigurationFailedError`,
  `EventDeliveryRejected`, `ExporterClosed`. `emit` only admits to bounded memory;
  commitment is reported solely from a validated acknowledgement (`201`/`200`), and
  records that may have committed are flagged.
- Reliability behavior: bounded queues with a closure reserve, per-run ordering,
  bounded retries with full jitter, sticky uncertainty for requests that may have
  left the process, sink-wide `429`/`Retry-After` handling, bounded `flush`/`close`,
  and explicit pauses with `resume_auth()`, `resume_schema()`, `resume_deployment()`
  and `resume_endpoint()` for authentication, compatibility, unknown Deployment and
  endpoint problems. Held evidence is never silently dropped.
- Optional `HealthEvidenceSink` capability (`agent_reliability.ports.event_sink`),
  fanned out by the composite sink, plus an optional `indicator=` argument on
  `RunHandle.record_evaluation_failure(...)`, so evaluation failures and final
  measurement health reach exporters. Existing `EventSink` implementations stay valid.
- Run lifecycle integration: when the configured sink supports the optional
  capability, `AgentReliability` now submits the final measurement-health report and
  releases the exporter's run binding when a run finishes; `CompositeEventSink` fans the
  capability out and isolates each child. Sinks that do not implement it are
  unaffected.
- **Fail-closed indicator policy.** The `indicator` is the only free-text wire field, so
  both sinks now require an explicit choice: `indicator_allowlist=[...]` (only these exact
  names may leave the process; others are rejected before queueing and never logged) or the
  deliberate `allow_unrestricted_indicators=True`. A sink given neither raises
  `ConfigurationError`. This is a behaviour change relative to the `1.3.0rc1` pre-release;
  see the migration notes in [docs/RELEASE_NOTES_1_3.md](docs/RELEASE_NOTES_1_3.md).
- Security posture: certificate and hostname verification are always on; redirects
  are never followed; plaintext HTTP is accepted only for literal loopback
  (`127.0.0.0/8`, `[::1]`); ambient proxy/CA/cookie/netrc configuration is ignored;
  explicit `proxy` and `ca_bundle` options; credentials, URLs and evidence never
  appear in diagnostics.
- Data-only exporter contract fixtures under `tests/fixtures/`, with a Python verifier
  (`scripts/verify_p28_fixtures.py`) and a Node reference check
  (`scripts/verify_p28_reference.mjs`).

### Fixed

- Before this exporter is released, its TLS handling was corrected: with the real
  `httpx`/`httpcore` stack a certificate-verification failure is visible only through
  the exception's `__context__`, which the first implementation did not follow, so
  repeated verification failures exhausted retries instead of pausing the endpoint. The
  classifier now walks `__cause__` and `__context__` (bounded, cycle-safe) and
  recognizes a verification failure only for an attempt that had not yet sent a
  request. The third consecutive verification failure pauses endpoint delivery and
  holds the evidence for `resume_endpoint()`; other network failures keep their ordinary
  classification and neither count nor reset the streak (any completed HTTP exchange
  or `resume_endpoint()` resets it). Through an explicit `proxy`, the tunnel-opening
  CONNECT request no longer counts as having sent the evidence request. A response body
  trickled past 30 seconds is abandoned and retried instead of pinning a worker.

### Changed

- Documentation: the exporter classification is recorded in `docs/GA_CONTRACT.md`
  (see that file for the authoritative class; the documented consumer entry points are
  named in `docs/HTTP_EXPORTER.md`).
- The source distribution no longer includes `CLAUDE.md`, `AGENTS.md` or the internal
  internal review/execution reports. `verify_release_artifacts.py` now also fails if either
  artifact contains private-key material (PEM/PGP blocks, key-like file names), local developer
  paths (Unix, macOS temp and Windows forms), or internal instruction/report files, and it is
  covered by planted-case tests. Public documentation, the licence and all packaging inputs remain.
- Idle exporter workers no longer build a full status snapshot every 10 ms (idle cost
  with 900 history rows fell from about 2.7% to about 0.4% of one core).
- CI and release workflows and `CONTRIBUTING.md` install the `http` extra so the
  exporter tests and type checks run.
- Release validation (`scripts/verify_release_artifacts.py`) also fails if either
  artifact contains private-key material. The real-TLS regression tests generate
  disposable certificates at test time (development-only dependency `cryptography`
  in the `dev` extra); no key is stored in the repository or shipped.

## [1.2.1] - 2026-09-08

Documentation-only patch release. No production code, public API, or
runtime behavior changes.

### Documentation

- Reworked the public project description to focus on developer-facing
  capabilities instead of internal milestone names.
- Clarified the standalone/local-first usage model and zero mandatory
  runtime dependency guarantee.
- Improved first-run discoverability on PyPI/GitHub.

## [1.2.0] - 2026-09-08

Developer-adoption additive release ("DX-1 — Developer Adoption").
Existing public APIs, reliability/SLO semantics, `UnknownPolicy` behavior,
the evaluator protocol, degraded-mode behavior, OTel behavior, and
provenance semantics are unchanged. Base runtime dependency count remains
zero.

**Naming note:** this milestone is referred to as **"DX-1 — Developer
Adoption"**, not "M8", in this and future release-facing documentation.
`docs/ROADMAP.md` already has an unrelated, older, still-planned milestone
named "M8 — Framework integrations" (separate adapter packages such as
`agent-reliability-langchain`); this developer-adoption work is not that
effort and does not renumber or otherwise change that roadmap entry. (Some
in-repo test/module names and prior commit messages still say "m8"/"M8" for
this milestone; those are not rewritten here — see the individual files'
docstrings for a pointer back to this note.)

### Added

- `agent_reliability.evaluation.EvaluationOutcome` as an additive re-export
  of `agent_reliability.domain.EvaluationOutcome` (same object; fixes an
  ImportError-on-first-try friction point — every sibling evaluation type
  already lived in `agent_reliability.evaluation`).
- `agent_reliability.reliability.evaluate_reliability_or_raise(...)` and
  `AggregationConflictError`: a convenience wrapper around
  `evaluate_reliability(...)` that raises instead of returning
  `AggregationConflict`, for call sites with no recovery path other than
  failing loudly. The explicit, non-raising API is unchanged.
- Built-in evaluators in `agent_reliability.evaluation`: `ContainsEvaluator`,
  `RegexMatchEvaluator` (stdlib `re` only, fails fast on a malformed pattern
  at construction time), `LatencyThresholdEvaluator` (explicit
  developer-supplied duration; a missing measurement is `UNKNOWN`, never
  `FAIL`), and `ToolCalledEvaluator`/`ToolNotCalledEvaluator` (operate only
  on a bounded `frozenset[str]` of tool names, never arguments or results).
- New `agent_reliability.reporting` namespace: `format_report(...)` (human-
  readable text) and `report_to_dict(...)` (JSON-compatible primitive
  structures) render an existing `ReliabilityReport` without recomputing any
  of its values.
- New `agent_reliability.testing` namespace: `assert_slo_met(...)`, a
  framework-neutral assertion helper (zero runtime dependency, no pytest
  plugin) usable from `pytest`, `unittest`, or plain scripts.
- Three new runnable, contract-tested examples:
  `examples/builtin_evaluators_quickstart.py`, `examples/slo_assertion.py`,
  and `examples/tool_call_evaluators.py`.
- New task-first docs: `docs/EVALUATE.md`,
  `docs/MEASURE_RELIABILITY_LOCALLY.md`, `docs/TEST_RELIABILITY.md`, linked
  from `docs/README.md` and `docs/QUICKSTART.md`.
- `jsonschema`-backed `JsonSchemaEvaluator` was deliberately **not** added:
  it would either require a new mandatory/optional dependency or a
  hand-rolled, non-compliant partial validator. Deferred pending a real
  design for that tradeoff.

### Fixed

Pre-merge remediation following independent review, before this branch
merges. No public symbol was added or removed; no reliability/SLO/OTel/
`UnknownPolicy`/`EvaluatorIdentity` semantic was changed.

- `ContainsEvaluator(substring="")` is now rejected with `ValueError` at
  construction time. It previously accepted an empty substring, which made
  the evaluator PASS on every input (Python's own `"" in value` is always
  `True`) — a silent, always-100%-reliability misconfiguration. A
  whitespace-only substring (e.g. `" "`) is still accepted; only the truly
  empty string is rejected.
- `report_to_dict(...)` no longer emits rounded `*_float` convenience
  fields (`pass_ratio_float`, `fail_ratio_float`, `target_float`,
  `remaining_fraction_float`, `value_float`) alongside the exact
  numerator/denominator representation. Only the exact representation
  remains; `format_report`'s human-readable text output is unaffected.
- `tests/compat/test_public_api_1_0.py` had been loosened from exact export
  equality to a subset check applied globally, which silently removed
  exact-lock protection from the five 1.0 namespaces this milestone did not
  touch (`domain`, `sdk`, `ports`, `adapters`, `adapters.otel`). Those five
  are exact-locked (`==`) again; only `evaluation` and `reliability` (the
  two namespaces this milestone legitimately grew) keep a baseline-subset
  (`<=`) check, with their full current export set separately exact-locked
  in `tests/unit/test_package.py`.
- `ToolCalledEvaluator`/`ToolNotCalledEvaluator` now also reject a
  blank-after-strip `tool_name` (e.g. `"   "`) at construction, not just an
  empty one; a non-blank name is still matched exactly, with no stripping.
- Added an explicit, non-vague docstring warning to each of the five new
  evaluators (`ContainsEvaluator`, `RegexMatchEvaluator`,
  `LatencyThresholdEvaluator`, `ToolCalledEvaluator`,
  `ToolNotCalledEvaluator`) stating that a configuration change which can
  change judgments must be paired with a manual `EvaluatorIdentity.version`
  or `configuration_id` bump — this pre-existing cohort-aggregation
  behavior is unchanged, only documented and now covered by a regression
  test.

## [1.1.1] - 2026-08-29

Measurement Health hardening release. Public APIs, reliability and SLO
semantics, runtime behavior, supported Python versions, and dependency
metadata are unchanged from `1.1.0`.

### Hardened

- Added a frozen 1.1 measurement-health API snapshot plus deterministic
  combined-failure, ordering, nested-run, async-concurrency, multiple-evaluator,
  privacy, retention, OTel, and reliability/SLO regression coverage.
- Added offline, contract-tested fail-open, fail-closed, and
  bounded-degradation application examples without introducing SDK
  authorization semantics or new public symbols.

## [1.1.0] - 2026-08-29

### Added

- First-class, vendor-neutral measurement health through the new
  `agent_reliability.measurement` namespace, with immutable `HEALTHY`,
  `DEGRADED`, and `UNAVAILABLE` states and bounded privacy-safe reason codes.
- Run-local health tracking for initialization, evaluator, timestamp, and
  event-delivery failures while preserving non-blocking instrumentation.
- `RunHandle.record_evaluation_failure(...)`, keeping execution failure
  distinct from `EvaluationOutcome.UNKNOWN`.
- Generic `MeasurementPolicy[T]` with application-owned results; the SDK
  defines no action criticality or authorization decisions.
- Independent health visibility on reliability reports and provenance
  conflicts without changing reliability mathematics.
- ADR-0009, focused documentation, deterministic failure injection, property,
  async/nesting, compatibility, and planted-secret tests.

### Compatibility and security

- Frozen 1.0 exports, callable signatures, event meanings, UNKNOWN semantics,
  SLO mathematics, and degraded-mode execution behavior remain unchanged.
- Health retains bounded structural enums, uses O(1) state per active run, and
  adds no base runtime dependency or payload/exception leakage channel.

## [1.0.1] - 2026-08-26

Documentation-only patch release. Public APIs, reliability semantics, runtime
behavior, supported Python versions, dependency metadata, and the stable 1.0
contract are unchanged.

### Fixed

- Replaced repository-relative links in the package README with canonical
  GitHub URLs so documentation and example links resolve correctly on PyPI
  and other package indexes as well as GitHub.
- Added a focused contract test that rejects package-index-unsafe relative
  links while allowing absolute URLs and same-document anchors.

## [1.0.0]

First General Availability release. The public contract frozen for `1.0.0rc1`
is unchanged; this release differs from `1.0.0rc1` only in version, release
metadata, and documentation status — no production code, public API, or
documented semantic changed. See [GA_CONTRACT.md](docs/GA_CONTRACT.md) for
the full normative 1.0 contract and [VERSIONING.md](docs/VERSIONING.md) for
the compatibility and deprecation policy this version now follows.

Stable, user-facing capabilities as of `1.0.0`:

- Safe synchronous and asynchronous agent instrumentation: instrumentation
  dependency failures are isolated from application code, and initialization
  failure degrades to a no-telemetry handle instead of raising.
- Optional OpenTelemetry trace interoperability, with the host owning the
  provider, sampling, propagation, processing, and export.
- Explicit `PASS`/`FAIL`/`UNKNOWN` evaluation outcomes, with evaluator
  execution failure kept categorically distinct from all three.
- A deterministic evaluator framework (`agent_reliability.evaluation`) with
  immutable evaluator identity, decisions, results, and provenance.
- Exact `fractions.Fraction` SLO, error-budget, and burn-rate mathematics,
  including explicit `UnknownPolicy` handling and defined no-data/
  zero-tolerance states.
- Provenance-safe local reliability aggregation
  (`agent_reliability.reliability`): incompatible measurement methodologies
  return a typed conflict rather than a misleading combined number.
- A typed public API (`py.typed` shipped, strict-mypy verified against the
  installed package) with zero base runtime dependencies and fully offline,
  local operation — no network service, database, or hosted platform is
  required.
- Privacy-first defaults throughout: no automatic capture of prompts,
  responses, tool arguments/results, exception messages, tracebacks, or
  arbitrary payloads.

This is an open-source SDK release. It does not include any hosted,
multi-tenant, or commercial control-plane functionality.

## [1.0.0rc1]

This first public release candidate establishes the frozen 1.0 contracts for
privacy-first agent instrumentation, synchronous and asynchronous run
lifecycles, instrumentation failure isolation, optional OpenTelemetry
interoperability, deterministic evaluation with provenance, exact SLO/error
budget/burn-rate mathematics, provenance-safe local reliability aggregation,
and a typed zero-base-dependency API.

### Changed

- M7 freezes the 1.0 public and semantic contracts, defines SemVer and
  deprecation policy, makes runtime `__version__` the package-metadata source,
  and excludes retained exceptions from `SdkDiagnostic` representations.

- M6 reframes the developer path around an executable quickstart, core
  concepts, framework-neutral integration guidance, and a product-first
  README. Public API review found no rename or semantic change necessary.

- M5 makes evaluator provenance operational: local aggregation fails closed
  with a typed, number-free conflict when indicator or methodology cohorts do
  not match. M1 remains the sole source of reliability mathematics.

- M4 extends `EvaluationRecorded` additively with optional immutable evaluator
  provenance and a bounded reason code. Existing `RunHandle.record(...)`
  remains a manual assertion and emits `provenance=None`.
- Evaluator execution failure is now explicitly distinct from
  `EvaluationOutcome.UNKNOWN`; safe execution never converts evaluator failure
  into agent `FAIL` or `UNKNOWN`.

- M3 OpenTelemetry interoperability adds an optional API-only trace-context
  bridge while preserving the M2.1 default path and failure isolation. The
  host owns provider, sampling, propagation, processing, and export.
- Agent run spans use a privacy allowlist, the constant `invoke_agent` name,
  and versioned Experimental `agent_reliability.*` attributes. Evaluations
  remain vendor-neutral events while OTel's log-based Events APIs mature.

- M2.1 runtime hardening: clock, run-ID, and internal run-start failures
  now enter a no-telemetry degraded mode so sync/async application bodies
  still execute. Degraded handles expose no fabricated IDs, valid
  `record()` calls are no-ops, and no lifecycle/evaluation events are emitted.
  This supersedes ADR-0004's original "clock/id-generator failure at
  `__enter__`/`__aenter__` may raise" sub-rule (that behavior turned out
  to prevent the application body from running at all, contradicting the
  ADR's own safety requirement) — see the new ADR-0005, which is now the
  authority on this boundary; ADR-0004's Status was changed to
  "Superseded by ADR-0005" and its original text left otherwise unedited,
  per the project's own ADR process.
- The default diagnostic logger now emits only sanitized structural
  metadata and the exception class name; it never renders exception
  messages, arguments, representations, or tracebacks (also ADR-0005).
- `AgentReliability(...)` now validates at construction that any
  supplied `sink`/`clock`/`run_id_generator`/`diagnostic_handler`
  structurally implements its port, raising `TypeError` immediately for
  a wrong object type, rather than failing later and less clearly.
- Clarified `EventSink` ordering, concurrency, exception, and lifecycle
  contracts; confirmed `CompositeEventSink` attempts all children and
  raises the first child `Exception` after fan-out.
- Explicitly classified `InMemoryEventSink` as an unbounded-retention
  test/local-inspection utility unsuitable for production.

### Added

- M7 adds public API/enum/signature compatibility tests, GA semantic and
  privacy golden tests, wheel-and-sdist release verification, supported-Python
  CI gates, and maintainer release/readiness documentation.

- M6 adds four contract-tested examples, clean installed-wheel/base/OTel-extra
  verification in CI, lightweight public issue templates, and the PEP 561
  `py.typed` marker. Base runtime dependencies remain empty.

- M5 local reliability engine:
  - immutable observation, cohort, conflict, and report values in
    `agent_reliability.reliability`;
  - pure `evaluate_reliability(...)` with explicit UNKNOWN policy and optional
    explicit burn-rate lookback;
  - exact M1-composed ratio, SLO, error-budget, and burn-rate results;
  - ADR-0008, `docs/LOCAL_RELIABILITY_ENGINE.md`, property/contract tests, and
    aggregation benchmarks;
  - no runtime dependency, I/O, persistence, logging, clock, registry,
    framework coupling, or commercial-platform coupling.

- M4 evaluator framework:
  - public `agent_reliability.evaluation` identity, decision, provenance,
    result, execution-failure, sync/async protocol, equality, and predicate
    types;
  - SDK `EvaluatorRunner` with explicit sync/async methods, injected clock, and
    existing sanitized diagnostics;
  - `RunHandle.record_evaluation(...)` for associating completed attributable
    results with a run;
  - `docs/EVALUATOR_FRAMEWORK.md`, `docs/EVALUATION_PROVENANCE.md`, and
    ADR-0007;
  - no new runtime dependency, provider/framework coupling, input capture,
    registry, timeout system, or OTel evaluation mapping.

- M3 `RunContextBridge`/`RunContextScope`, optional
  `OpenTelemetryRunContextBridge`, ADR-0006, `docs/OTEL_MAPPING.md`, real OTel
  context/parentage/failure tests, and comparison benchmarks.

- Milestone M2: the Python instrumentation SDK, under
  `agent_reliability.sdk` (not the package root), plus new
  `agent_reliability.ports`/`agent_reliability.adapters` runtime types:
  - `sdk`: `AgentReliability`, `RunHandle`, `current_run()`,
    `DiagnosticHandler`/`LoggingDiagnosticHandler`/`SdkDiagnostic`
  - `ports`: `Clock`, `RunIdGenerator`, `EventSink`,
    `RunStarted`/`RunCompleted`/`RunFailed`/`EvaluationRecorded`/`InstrumentationEvent`
  - `adapters`: `SystemClock`, `UuidRunIdGenerator`, `NoOpEventSink`,
    `InMemoryEventSink`, `CompositeEventSink`
  - ADR-0003 (SDK runtime/context architecture) and ADR-0004
    (instrumentation failure isolation) — the latter defines the exact
    rule for what raises and what is suppressed, applied consistently
    across the SDK.
  - `benchmarks/bench_sdk.py`: the first milestone with a real runtime
    path to measure (engineering baselines only, not marketing claims).
  - No M1 (`agent_reliability.domain`) code was modified. No new
    runtime dependencies (standard library only).

- Milestone M1: the reliability domain kernel, under
  `agent_reliability.domain` (not the package root). Pure, typed,
  deterministic, zero I/O:
  - `EvaluationOutcome` (`PASS`/`FAIL`/`UNKNOWN`)
  - `AgentIdentity`
  - `AgentRun`, `RunStatus` (minimal four-state lifecycle)
  - `UnknownPolicy`, `ObservationCounts`, `RatioResult`, `compute_ratio`
  - `ObjectiveDirection`, `Slo`, `SloStatus`, `SloEvaluation`, `evaluate_slo`
  - `BudgetStatus`, `ErrorBudget`, `BurnRate`, `compute_error_budget`,
    `compute_burn_rate`
  - ADR-0002 resolves the ratio-math and undefined-data semantics this
    kernel implements, correcting an ambiguity found in the M0
    `SLO_SEMANTICS.md` draft. All public symbols remain pre-alpha with
    no compatibility guarantee (see `docs/COMPATIBILITY.md`).

- Repository foundation (milestone M0): engineering principles,
  architecture and domain-model specifications, telemetry contract
  approach, SLO/error-budget/burn-rate mathematics specification,
  security threat model, testing strategy, ADR process
  (ADR-0001: architecture and dependency boundaries), and CI.
- `agent_reliability` package skeleton: layered `domain` / `application`
  / `ports` / `adapters` / `experimental` structure, all currently
  empty placeholders. Public API is limited to `__version__`.
