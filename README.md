<div align="center">

<img src="assets/banner/hero.svg" width="100%" alt="Sankara Rao, AI Engineer. Generative AI, agentic systems, enterprise AI and backend engineering.">

<p>
<a href="#about">About</a> ·
<a href="#build">What I build</a> ·
<a href="#arsenal">Arsenal</a> ·
<a href="#genai">GenAI</a> ·
<a href="#projects">Projects</a> ·
<a href="#interests">Interests</a> ·
<a href="#stats">Stats</a> ·
<a href="#connect">Connect</a>
</p>

</div>

> **I architect intelligent systems, not just models.**
> From retrieval to reasoning to the product around it, I build AI that is grounded in evidence, checked by code and approved by people.

Hi, I'm **Sankara Rao**, an AI engineer working on generative and agentic AI for enterprise problems in compliance, documents, hiring and finance. I care about the whole system around the model: retrieval, validation, evaluation, APIs and a product people can trust.

<p align="center"><img src="assets/banner/divider.svg" width="100%" alt=""></p>

<a name="about"></a>
<img src="assets/banner/section-about.svg" width="100%" alt="Section 01, profile: About me">

- **Focus.** Generative AI, agentic workflows, enterprise AI architecture, intelligent automation, and the backend engineering that carries them.
- **How I build.** Numbers come from deterministic code. Models predict or explain. Validators and people decide.
- **What I ship.** Working products, not just notebooks: APIs, dashboards, automated test suites and evaluation harnesses.
- **Mindset.** Start from the business problem, then say plainly what the data does and does not support. Synthetic data is labeled as synthetic, and unfinished features are marked unfinished.

<a name="build"></a>
<img src="assets/banner/section-build.svg" width="100%" alt="Section 02, capabilities: What I build">

<p align="center"><img src="assets/illustrations/what-i-build.svg" width="100%" alt="Six capability areas: grounded document AI, agentic workflows, enterprise backends, forecasting and scoring, computer vision apps, intelligent automation."></p>

<a name="arsenal"></a>
<img src="assets/banner/section-arsenal.svg" width="100%" alt="Section 03, stack: Technical arsenal">

<p align="center"><img src="assets/illustrations/arsenal.svg" width="100%" alt="Technical arsenal grouped by area. The same list is available as text below."></p>

<details>
<summary>The same list as text</summary>

- **Generative AI and agents:** LLM tool use, RAG, hybrid retrieval, agent orchestration, guardrails and validators, prompt-injection defense, LLM evaluation, LLM provider failover
- **Retrieval and data stores:** FAISS, Pinecone, BM25, TF-IDF, LangChain, PostgreSQL, MySQL, SQLite
- **ML and computer vision:** PyTorch, scikit-learn, pandas, forecasting, explainable scoring, ranking, YOLOv8, OpenCV, DeepFace
- **Backend and systems:** Python, FastAPI, Pydantic, SQLAlchemy, Alembic, REST and SSE streaming, JWT and RBAC, pytest, sqlglot
- **Frontend and product:** Next.js, React, TypeScript, Tailwind CSS, Vite, Streamlit, approval-gated workflows
- **Delivery and operations:** Docker, Docker Compose, Hugging Face Spaces, Vercel, MLflow, browser-checked end-to-end tests

</details>

<a name="genai"></a>
<img src="assets/banner/section-genai.svg" width="100%" alt="Section 04, specialization: AI, ML and GenAI">

I specialize in making LLM systems **trustworthy enough for enterprise use**. Each point below links to code that shows it.

- **Grounded generation.** A validator rebuilds every answer, so a sentence survives only if its citation supports the numbers, dates and standards it states. → [Validator in the RFP agent](https://github.com/SEERAPUSANKARARAO/rfp-azentio)
- **Safe agent design.** Pricing, liability and SLA questions are routed to a human owner and never reach the model. Bracketed instructions aimed at an AI are stripped from RFP text before the model sees it, and a person approves every answer. → [Triage and injection guard in the RFP agent](https://github.com/SEERAPUSANKARARAO/rfp-azentio)
- **Text-to-SQL with guardrails.** The model writes SQL, an AST validator checks it, a read-only database user runs it, and every number in the reply is verified against the result. → [FinQuery AI](https://github.com/SEERAPUSANKARARAO/TBX-hack)
- **Retrieval beyond vectors.** Trust-aware structured scoring, BM25 and semantic reranking, and behavioral signals, in a funnel that is transparent end to end. → [Candidate ranking engine](https://github.com/SEERAPUSANKARARAO/intelligent-candidate-discovery)
- **Evaluation as a habit.** Golden sets, independent audits and published caveats, including where a result depends on a relaxed check. → [Golden-set evaluation in the RFP agent](https://github.com/SEERAPUSANKARARAO/rfp-azentio)
- **Forecasting and explainable scoring.** Cash-flow forecasts with confidence bands, and credit-health scores that give reasons for each decision. → [Cash-Flow Copilot](https://github.com/SEERAPUSANKARARAO/cash-flow-copilot), [MSME Financial Health Card](https://github.com/SEERAPUSANKARARAO/msme-financial-health-card)

<p align="center"><img src="assets/illustrations/agentic-loop.svg" width="100%" alt="The grounded agent loop: plan, retrieve, act, verify, respond, with a human in the loop."></p>

<p align="center"><img src="assets/illustrations/system-stack.svg" width="100%" alt="The model is one layer of six: product and UI, APIs and services, guardrails and validators, reasoning, retrieval and memory, data and ingestion, with evaluation across all of them."></p>

<a name="projects"></a>
<img src="assets/banner/section-projects.svg" width="100%" alt="Section 05, selected work: Featured projects">

Public repositories link out. Private work is summarized without confidential detail.

<a name="project-01"></a>

<img src="assets/projects/01-document-ai.svg" width="100%" alt="Enterprise Document AI and Compliance Automation: a grounded RFP response agent.">

**Problem.** RFPs ask hundreds of compliance questions whose answers sit in scattered documents. An unsupported "we comply" is a commercial and legal risk.

**Solution.** An agent that drafts answers only from approved sources, cites every claim, flags missing, stale or conflicting evidence, and leaves every approval to the sales engineer.

<details>
<summary>Architecture, capabilities and stack</summary>

```mermaid
flowchart TD
  A[Import RFP<br/>xlsx, docx, pdf]:::n --> B{Owner triage}:::n
  B -->|pricing, legal, SLAs| H[Routed to a human owner]:::human
  B -->|answerable| C[Hybrid retrieval<br/>approved sources only]:::n
  C --> D[LLM drafts<br/>one call per requirement]:::n
  D --> E[Validator rebuilds the answer<br/>citations, numbers, standards]:::hot
  E --> F[Reviewer approves,<br/>edits or flags]:::human
  F --> G[Export in the RFP's format<br/>plus compliance matrix]:::n
  classDef n fill:#0B1730,stroke:#3D7BFF,color:#E8F0FF,stroke-width:1.5px
  classDef hot fill:#14407F,stroke:#22D3EE,color:#FFFFFF,stroke-width:1.5px
  classDef human fill:#1B1340,stroke:#8B5CF6,color:#E8F0FF,stroke-width:1.5px
  linkStyle default stroke:#3D7BFF,stroke-width:1.5px
```

**Core capabilities**

- Owner triage keeps pricing, liability, SLAs and named customer references away from the model.
- A status needs evidence: with no surviving cited sentence the answer is "Cannot Confirm", whatever the model claimed.
- Confidence is computed from retrieval coverage, claim support and freshness, never self-reported. Flags cover stale, conflicting, missing, unsupported and injected content.
- Gap analysis and a compliance matrix, with exports written back in place to XLSX and DOCX. Review copies are stamped as drafts.
- When a model quota runs out the job pauses; it never invents text.
- **Verification.** 489 offline tests. A live-model run on 74 synthetic sample requirements met every expectation after one over-literal check was corrected (72 of 74 against the original strict key). The repository documents the caveats.

**Stack:** Python · FastAPI · hybrid retrieval · multi-provider LLM gateway with key pools, quota tracking and failover · XLSX, DOCX and PDF parsers · server-sent job events · pytest and a 31-step browser check

</details>

**Repository:** [SEERAPUSANKARARAO/rfp-azentio](https://github.com/SEERAPUSANKARARAO/rfp-azentio)

<a name="project-02"></a>

<img src="assets/projects/02-reged-eddie.svg" width="100%" alt="ReGed – Eddie, Enterprise Multi-Agent AI: an enterprise multi-agent AI system.">

Private work: client and data details are intentionally omitted, so there is no repository to link.

<a name="project-03"></a>

<img src="assets/projects/03-resume-matching.svg" width="100%" alt="AI Resume Screening and Matching System: ranks the top 100 of 100,000 candidate profiles.">

**Problem.** Ranking 100,000 candidate profiles for a senior AI role is hard when keyword search rewards keyword stuffing and misses engineers who never write the buzzwords.

**Solution.** A transparent four-stage offline funnel that trusts corroborated evidence over claimed keywords and explains every pick with cited evidence.

<details>
<summary>Architecture, capabilities and stack</summary>

```mermaid
flowchart TD
  A[100,000 candidate profiles<br/>streamed JSONL]:::n --> B[Stage 1: trust-aware structured pre-score<br/>skills, career, experience]:::n
  B --> C[Stage 2: recall top ~2,000]:::n
  C --> D[Stage 3: hybrid rerank<br/>BM25 plus semantic]:::hot
  D --> E[Stage 4: behavioral signals,<br/>JD penalties, honeypot floor]:::n
  E --> F[Top 100 with evidence-cited reasons]:::human
  classDef n fill:#0B1730,stroke:#3D7BFF,color:#E8F0FF,stroke-width:1.5px
  classDef hot fill:#14407F,stroke:#22D3EE,color:#FFFFFF,stroke-width:1.5px
  classDef human fill:#1B1340,stroke:#8B5CF6,color:#E8F0FF,stroke-width:1.5px
  linkStyle default stroke:#3D7BFF,stroke-width:1.5px
```

**Core capabilities**

- **Trust over keywords.** A self-claimed "expert" skill with no duration or endorsements collapses in weight, so stuffed profiles gain nothing.
- Credits real builders who describe their work in plain language, and applies the job description's own disqualifiers: services-only, research-only, framework-only and job-hopping profiles.
- Integrates 23 behavioral signals and floors out impossible profiles (the dataset's honeypots).
- Runs offline on CPU in about 80 seconds, under 2.5 GB.
- On its labeled evaluation harness the full system scores 0.93 composite, against 0.58 for BM25 alone and 0.10 for embeddings alone.

**Stack:** Python · NumPy and SciPy · scikit-learn (TF-IDF, BM25) · FastAPI · Streamlit · optional BGE, FAISS, LambdaMART and cross-encoder stages

</details>

**Repository:** [SEERAPUSANKARARAO/intelligent-candidate-discovery](https://github.com/SEERAPUSANKARARAO/intelligent-candidate-discovery)

<a name="project-04"></a>

<img src="assets/projects/04-transliteration.svg" width="100%" alt="English–Japanese Transliteration System: converts text between English and Japanese scripts.">

Private work, so there is no repository to link.

<a name="project-05"></a>

<img src="assets/projects/05-askhr.svg" width="100%" alt="AskHR Conversational AI: a conversational assistant for HR questions.">

Also private work; the summary on the card is all that is published.

<a name="project-06"></a>

<img src="assets/projects/06-ml-vision.svg" width="100%" alt="Machine Learning and Computer Vision: accident anticipation from dashcam video, people tracking and face matching.">

**Problem.** Turn raw video and tabular signals into predictions a person can inspect: when a crash risk rises, who is moving through a scene, how a business's health is changing.

**Solution.** Working models behind dashboards that show their outputs and, where it matters, their reasons.

<details>
<summary>Architecture, capabilities and stack</summary>

```mermaid
flowchart LR
  V[Dashcam clip]:::n --> F[Feature extraction<br/>YOLO geometry, MViT embeddings]:::n
  F --> M[ASDSN model<br/>dual-stream, GRU]:::hot
  M --> R[Per-frame risk<br/>crash and alert heads]:::n
  R --> D[React dashboard<br/>timeline, heatmap, ablations]:::human
  classDef n fill:#0B1730,stroke:#3D7BFF,color:#E8F0FF,stroke-width:1.5px
  classDef hot fill:#14407F,stroke:#22D3EE,color:#FFFFFF,stroke-width:1.5px
  classDef human fill:#1B1340,stroke:#8B5CF6,color:#E8F0FF,stroke-width:1.5px
  linkStyle default stroke:#3D7BFF,stroke-width:1.5px
```

**Projects**

- **[ASDSN accident anticipation](https://github.com/SEERAPUSANKARARAO/accident-anticipation)** (M.Tech final-year project). Alert-Supervised Dual-Stream Network on the Nexar Collision Prediction dataset. The dashboard shows a per-frame risk timeline, GRU attention heatmap and an ablation panel across seven variants.
- **[TrackVision](https://github.com/SEERAPUSANKARARAO/TrackVision).** YOLOv8 detection and tracking of people in video, with a Streamlit dashboard.
- **[SnapMatch](https://github.com/SEERAPUSANKARARAO/SnapMatch).** DeepFace-based similarity matching of one input image against a set of images.
- **[MSME Financial Health Card](https://github.com/SEERAPUSANKARARAO/msme-financial-health-card).** An explainable 7-dimension credit-health score from alternate data (GST, bank and UPI, Account Aggregator, EPFO). On held-out **synthetic** MSMEs it reaches AUC 0.83 against 0.61 for a structured-data-only baseline; real-world validation is still pending, as the repository states.

**Stack:** Python · PyTorch · Ultralytics YOLO · OpenCV · DeepFace · scikit-learn · FastAPI · React and Vite · Streamlit

</details>

#### Also built: products and hackathon projects

| Project | What it does |
|---|---|
| [**Vyapora**](https://github.com/SEERAPUSANKARARAO/vyapora) | Intelligence layer for Indian small merchants: tested analytics tools, payment reconciliation, forecasting and a grounded assistant. Recommendations are drafts that need approval. Runs on synthetic data and is not yet validated with real merchants. |
| [**Cash-Flow Copilot**](https://github.com/SEERAPUSANKARARAO/cash-flow-copilot) ([live demo](https://cash-flow-copilot-rho.vercel.app)) | Forecasts a small business's cash crunch 60 days out, learns each customer's payment delay, ranks which invoices to chase and drafts reminders the owner approves. |
| [**FinQuery AI**](https://github.com/SEERAPUSANKARARAO/TBX-hack) | Plain-English questions about bank transactions, answered from validated read-only SQL with masked account data. |
| [**Customer Service OpenEnv**](https://github.com/SEERAPUSANKARARAO/customer-service-env) | An OpenEnv environment for training and evaluating AI customer-support agents. |

<a name="interests"></a>
<img src="assets/banner/section-interests.svg" width="100%" alt="Section 06, curiosity: Engineering interests">

- **Trustworthy generation.** Citations, validators and "cannot confirm" as a first-class answer.
- **Evaluating LLM systems.** Golden sets, independent audits, and honest reporting of what a number does and does not show.
- **Agent safety.** Registered tools, approval gates and treating retrieved text as untrusted input.
- **Retrieval beyond embeddings.** Hybrid ranking, trust-aware scoring and behavioral signals.
- **Explainable ML in finance.** Reason codes, early-warning signals and scoring for thin-file small businesses.
- **AI for small businesses in India.** Merchants, MSMEs and the tools they already use.

<a name="stats"></a>
<img src="assets/banner/section-stats.svg" width="100%" alt="Section 07, numbers: GitHub statistics">

<p align="center"><img src="assets/stats/overview.svg" width="100%" alt="GitHub overview: public repositories, contributions, commits, repositories with commits and days with activity over the last twelve months."></p>

<p align="center"><img src="assets/stats/languages.svg" width="100%" alt="Language share by code size across public repositories."></p>

<sub>Generated from the GitHub API by a scheduled workflow and stored in this repository, so nothing depends on a third-party widget. Counts are public activity only; the language chart excludes notebooks.</sub>

<a name="activity"></a>
<img src="assets/banner/section-activity.svg" width="100%" alt="Section 08, live: Recent activity">

<p align="center"><img src="assets/stats/contributions.svg" width="100%" alt="Contribution heatmap for the last twelve months."></p>

**Recently pushed**

<!--RECENT_START-->
| Repository | Updated | What it is |
|---|---|---|
| [vyapora](https://github.com/SEERAPUSANKARARAO/vyapora) | 2026&#8209;11&#8209;30 | Merchant intelligence platform for Indian small merchants: tested analytics, payment reconciliation |
| [rfp-azentio](https://github.com/SEERAPUSANKARARAO/rfp-azentio) | 2026&#8209;10&#8209;31 | Grounded RFP response agent: drafts only from approved sources, cites every claim |
| [TBX-hack](https://github.com/SEERAPUSANKARARAO/TBX-hack) | 2026&#8209;09&#8209;05 | FinQuery AI: ask plain-English questions about bank transactions |
| [cash-flow-copilot](https://github.com/SEERAPUSANKARARAO/cash-flow-copilot) | 2026&#8209;07&#8209;27 | Forecasts a small business's cash crunch 60 days out and drafts the invoice reminders that prevent it |
| [msme-financial-health-card](https://github.com/SEERAPUSANKARARAO/msme-financial-health-card) | 2026&#8209;07&#8209;01 | Explainable alternate-data credit-health score for Indian MSMEs (GST, bank/UPI, Account Aggregator, EPFO) |
<!--RECENT_END-->

<a name="connect"></a>
<img src="assets/banner/section-connect.svg" width="100%" alt="Section 09, contact: Connect">

<p align="center">
<a href="https://github.com/SEERAPUSANKARARAO"><img src="assets/icons/btn-github.svg" width="300" alt="github.com/SEERAPUSANKARARAO"></a>
&nbsp;
<a href="https://github.com/SEERAPUSANKARARAO?tab=repositories"><img src="assets/icons/btn-repositories.svg" width="260" alt="Browse all repositories"></a>
</p>

<!-- Add further contact links (LinkedIn, email) here as plain Markdown links or another <a><img></a> pair. -->

<p align="center"><img src="assets/banner/signature.svg" width="100%" alt="Sankara Rao. Build intelligent systems. Ship them responsibly."></p>
