# Sparkflows Copilot — Skill Files

This folder is the **source of truth for the Copilot skill-files bundles**. The zips here are the
bundles that get installed into a Sparkflows server so the Copilot can build Workflows and Pipelines
from a natural-language prompt.

The server does **not** read this folder directly. A bundle only takes effect once it is installed
into a running Sparkflows instance — either uploaded through the UI or dropped into the server's
`conf/` directory.

---

## What is a skill-files bundle?

A skill-files bundle is a ZIP containing everything the model needs to author a valid Sparkflows
JSON artifact:

- a **SKILL.md** — the step-by-step procedure the model must follow;
- a **node library** — one JSON file per node, injected verbatim into the generated artifact;
- **references** — a node index, catalogs, the JSON schema, and worked examples.

At request time Sparkflows uploads the ZIP to the GenAI provider's Files API and mounts it in the
model's **code-interpreter sandbox** under `/mnt/data`. The system prompt tells the model to unzip it,
read the SKILL.md, then read only the specific node/reference files it needs before emitting JSON.

This is what "Skill Files" mode means, as opposed to the "Default" mode which answers from the
BM25/RAG node index instead.

---

## Bundles in this folder

| File | Entity | Variant | Installed filename on the server |
|---|---|---|---|
| `workflow_skill_files_scala.zip` | Workflow | `scala` engine | `conf/workflow_skill_files_scala.zip` |
| `workflow_skill_files_pyspark.zip` | Workflow | `pyspark` engine | `conf/workflow_skill_files_pyspark.zip` |
| `pipeline_skill_files_airflow.zip` | Pipeline | `airflow` | `conf/pipeline_skill_files_airflow.zip` |

---

## Turning on Skill Files mode

Skill files are only consulted when the Copilot is configured to use them.

1. Go to **Administration ▸ AI Assistant**.
2. Edit (or create) the AI Assistant and set **Generation Mode** to **Skill Files** (the alternative is
   **Default**, which uses the RAG node index).
3. The GenAI connection must be **OpenAI** or **Azure OpenAI** — skill files are delivered through the
   provider's Files API + code interpreter, which no other connection type exposes.

Mode is stored per Copilot in `copilot.response_generation_mode` (`skillFiles` / `default`).

> If the node-search (RAG) service is unavailable, the server falls back to Skill Files mode
> regardless of what is configured, because there is no index to answer from.

---

## Installing a bundle

### Option A — Upload through the UI (recommended)

**Administration ▸ AI Assistant ▸ Skills**

- The **System** tab lists the built-in bundle for every slot, and whether the file is actually
  present on disk. These cannot be edited or deleted.
- The **User** tab lists bundles you have uploaded. Upload a zip for a slot and it **overrides** the
  built-in bundle for that entity everywhere. Delete it to fall back to the built-in one.

Rules enforced by the upload endpoint:

- `.zip` only, one file per request.
- Each slot holds exactly **one** bundle. Uploading replaces whatever was there, even if the
  filename differs.
- Max size is 25 MB by default (`copilot.skills.upload.maxSize`, in bytes).

Uploads land in `conf/copilot-skills/` renamed to `<category>_<variant>__<original-name>.zip`, e.g.

```
conf/copilot-skills/workflow_scala__workflow_skill_files_scala.zip
conf/copilot-skills/pipeline_airflow__pipeline_skill_files_airflow.zip
```

The `__` separates the slot prefix from your original filename — don't rename these by hand, or the
file stops matching its slot.

REST equivalents (`/api/v1/copilot-skill-files`):

```bash
# list
GET  /api/v1/copilot-skill-files?source=SYSTEM|USER&category=WORKFLOW|AGENT|PIPELINE|APP

# upload (multipart)
POST /api/v1/copilot-skill-files/upload?category=WORKFLOW&variant=scala

# remove the override, restoring the built-in bundle
DELETE /api/v1/copilot-skill-files?category=WORKFLOW&variant=scala
```

### Option B — Drop into the server's `conf/`

Copy the zip into the Sparkflows install's `conf/` directory using **the exact filename** the
resolver expects (see the table above). This is the "built-in"/System bundle:

```
<FIRE_HOME>/conf/workflow_skill_files_scala.zip
<FIRE_HOME>/conf/workflow_skill_files_pyspark.zip
<FIRE_HOME>/conf/pipeline_skill_files_airflow.zip
```

Resolution order for every request is: **uploaded override (`conf/copilot-skills/`) first, then the
built-in bundle in `conf/`.**

---

## Updating a bundle

Replacing a zip is safe at runtime — **no server restart is needed**.

The provider file id is cached per `(connection, absolute zip path)` and keyed on the zip's
**last-modified timestamp**. Overwriting the file changes that timestamp, so the next request
re-uploads it. Uploading through the UI additionally evicts the cache entry explicitly.

Practically: edit the bundle here → re-zip → upload (or copy into `conf/`) → next Copilot request
picks it up.

---

## Expected bundle layout

The system prompt names the paths the model must read, so the ZIP's internal structure is part of the
contract. Paths are relative to the ZIP root after unzipping.

### Workflow bundles

```
skills/workflow-creation/SKILL.md      <- read for a new workflow
skills/workflow-update/SKILL.md        <- read when updating an existing one
workflow-references/workflow-node-index.md
workflow-references/workflow-nodes-catalogs/
workflow-references/workflow-schema.md
workflow-references/example-workflows/
workflow-nodes/<category>/<node>.json  <- injected verbatim into the workflow
README.md
```

Both `workflow_skill_files_scala.zip` and `workflow_skill_files_pyspark.zip` follow this layout. Each
is **pre-filtered to nodes compatible with that engine** — the skills never ask the user which engine
to use, because the engine is fixed by which bundle got mounted.

### Pipeline bundle

The prompt tells the model to read:

```
skills/pipeline-creation/SKILL.md
skills/pipeline-update/SKILL.md
pipeline-references/pipeline-node-index.md
pipeline-references/pipeline-schema.md
pipeline-references/example-pipelines/example-pipeline.json
pipeline-nodes/<category>/<node>.json
```


## Airflow enabled vs disabled (Pipeline Copilot only)

The Pipeline Copilot reads the deployment's `airflow_enabled` flag and adjusts the prompt:

- **Airflow enabled** — every node in the bundle is available.
- **Airflow disabled** — the model may use **only** `fire.pipelineNodes.Workflow` and
  `fire.pipelineNodes.TriggerNextPipeline`, whatever the user asks for. Pipelines become a sequence
  of workflow steps optionally ending in a trigger.

This restriction lives in the prompt, not in the bundle, so the same zip serves both cases.

---

## Troubleshooting

Grep the server log for these — every step logs the paths it used.

| Log / error | Meaning |
|---|---|
| `SKILL-FILES mode selected` | The Copilot is in Skill Files mode and took this path |
| `DEFAULT (RAG) mode` | Skill files were **not** used — check the Copilot's Generation Mode |
| `WorkflowSkillFileService: engine 'x' -> shipped bundle path '...'` | The exact file it is looking for |
| `SkillFileUpload: CACHE HIT — reusing file id` | The zip is unchanged; nothing was re-uploaded |
| `SkillFileUpload: UPLOADING zip ... reason: zip changed on disk` | Your replacement was picked up |
| `Workflow Copilot skill files not found for engine 'x' at ...` | No override and no built-in zip at that path |
| `Pipeline Copilot skill files not found at ...` | Same, for the pipeline bundle |
| `Unsupported workflow engine 'x'` | Only `scala`, `pyspark`, `polars` have workflow slots |

---
