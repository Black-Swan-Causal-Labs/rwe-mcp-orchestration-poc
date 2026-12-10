# Conversational prompts and coordinator instructions

The whole workflow was initiated and steered in natural language inside one Claude Projects (Beta) project. This folder keeps the human's messages **verbatim** (only formatting whitespace normalized; one sentence in message 02 is redacted at the investigator's request and marked in place), the coordinator's replies in the project chat, and each stage thread's final report. Times are UTC on 2026-12-10.

| File | Author | Time | Role in the workflow |
|---|---|---|---|
| [00-initial-idea.md](00-initial-idea.md) | Human (principal investigator) | 01:32 | Describes the MCP stack and asks whether Projects can orchestrate it |
| [01-servers-and-workflow.md](01-servers-and-workflow.md) | Human | 01:36 | Names the servers, asks for local stdio, defines the six-step workflow |
| [02-poc-objectives-and-paper-criteria.md](02-poc-objectives-and-paper-criteria.md) | Human | 01:47 | POC objectives, paper-selection criteria, recording requirements |
| [03-human-review-approval.md](03-human-review-approval.md) | Human | 02:10 | Stage 4 checkpoint: approval with qualifications A to C |
| [04-repository-request.md](04-repository-request.md) | Human | 03:07 | Request to publish this repository |
| [coordinator-messages.md](coordinator-messages.md) | Coordinator (Claude) | 01:30 to 03:07 | Everything the coordinator said in the project chat |
| [coordinator-note-to-repository-thread.md](coordinator-note-to-repository-thread.md) | Coordinator | 03:07 | The only coordinator-to-thread instruction that could be exported verbatim |
| [thread-reports.md](thread-reports.md) | Stage threads (Claude) | 01:39 to 02:20 | Each stage thread's final report to the human |

**What is missing, and why.** When the coordinator started a stage thread it passed the human's message plus a private instruction note. The platform shows the thread's root message and replies, but not those private notes, so the notes for stages 0 to 5 could not be exported. What each thread was asked to do is evident from the human's messages above, the thread's checklist, and the stage README and provenance file it wrote (`stages/NN-*/`). The note sent to the repository thread was visible to that thread and is reproduced in full.

The human also uploaded one file in the conversation (the article's supplement, 01:52). It is not redistributed here; see [`../docs/sanitization-and-copyright.md`](../docs/sanitization-and-copyright.md).
