# Capstone — tracks, requirements, evaluation criteria

> Local working copy of the capstone rules, synced 2026-12-17 from the
> authoritative source:
> [`projects/README.md` upstream](https://github.com/DataTalksClub/production-ai-agents-for-media-generation/blob/main/projects/README.md).
> Check upstream for later changes. **Our track: Standard.**

Build a project that generates images, audio or video on Nebius Serverless
AI. Publish the code and document what you built so someone else can review
it.

## Choose a track

- **Standard** — *our track*: build a working media generation system that
  applies the course modules.
- **Research**: run an experiment to answer a question about media
  generation.

The project ideas can help choose a problem for either track. The optional
proposal template sketches the idea; the idea can change while working. The
platform collects the finished capstone.

## Standard requirements

- Build a multimodal agent with at least two tools and at least two GPU
  media models.
- Run the GPU workload on Nebius Serverless AI. Use asynchronous jobs with
  IDs and saved state. Show that you can interrupt a run and resume without
  repeating finished work.
- Process a batch of 100 input records for images and audio or 10 for video.
  Store the generated media in object storage.
- Evaluate quality against human-labelled examples. Compare your judge with
  those labels and report a baseline.
- Trace each run and report its success rate, p95 time per asset and cost
  per accepted asset. Set a service level objective (SLO) and check whether
  your run meets it.
- Document how to call the model APIs and connect to object storage.
- Publish the source code under the MIT licence.

## Peer review

Choose a submission attempt for your track and submit the public GitHub
repository and the commit to review. State the track in the repository
README and point reviewers to the run instructions and evidence.

After the submission deadline, the platform assigns three other projects to
review. Open each submitted commit, use the evaluation criteria for its
track, and write feedback that explains the scores. Complete the assigned
reviews by the deadline for the attempt chosen, and earn the minimum total
project score to pass (the minimum is set after reviewing how scores are
distributed).

## Submission dates

| Track | Attempt | Submit by | Review three projects by |
|---|---|---|---|
| Standard | Capstone Project (Attempt 0) | 7 Jan 2027 | 12 Jan 2027 |
| Standard | Capstone Project (Attempt 1) | 15 Jan 2027 | 22 Jan 2027 |
| Standard | Capstone Project (Attempt 2) | 29 Jan 2027 | 5 Feb 2027 |
| Research | Research Project (Attempt 0) | 7 Jan 2027 | 12 Jan 2027 |
| Research | Research Project (Attempt 1) | 15 Jan 2027 | 22 Jan 2027 |
| Research | Research Project (Attempt 2) | 29 Jan 2027 | 5 Feb 2027 |

All deadlines are at 23:59:59 UTC.

## Standard evaluation criteria

Reviewers score 11 criteria from 0 to 2, up to 22 points. At least 2 of the
3 media types should be used.

### Problem description

- 0: Problem is not described
- 1: Problem is described but shortly or not clearly
- 2: Problem is well described and it's clear what the problem the project solves

### End-to-End System on Nebius Serverless AI

- 0: There is no working end-to-end system that takes records in and produces media out on Nebius Serverless AI.
- 1: A working pipeline runs on Nebius Serverless AI, but the batch is incomplete (fewer records than required, or only part of the path works).
- 2: A production multimodal system runs on Nebius Serverless AI: records in, media out, and a batch of 100 image and audio records, or 10 video records.

### Agent

- 0: There is no agent, or only a single blocking script with no tools.
- 1: There is an agent, but it has fewer than two tools, or it does not orchestrate GPU work.
- 2: An agent with at least two tools orchestrates long-running GPU jobs, with job IDs and persisted state, not only blocking calls.

### Image generation

- 0: The project uses no GPU image model.
- 1: The project uses a GPU image model, but the run has no generated images in object storage.
- 2: The project uses a GPU image model to generate images for the run and saves them in object storage.

### Audio generation

- 0: The project uses no GPU audio model.
- 1: The project uses a GPU audio model, but the run has no generated audio in object storage.
- 2: The project uses a GPU audio model to generate audio for the run and saves it in object storage.

### Video generation

- 0: The project uses no GPU video model.
- 1: The project uses a GPU video model, but the run has no generated videos in object storage.
- 2: The project uses a GPU video model to generate videos for the run and saves them in object storage.

### Cost

- 0: There is no cost report.
- 1: A cost figure is present, but it has no per-asset or per-request breakdown.
- 2: A cost report explains the cost per asset or per request.

### Reliability

- 0: Failures and interruptions are not handled.
- 1: There is some retry or error handling, but a killed run cannot resume without redoing finished work.
- 2: A killed run resumes without redoing finished work.

### Observability

- 0: There are no traces, metrics or logs.
- 1: Some logs or metrics exist, but there is no per-request trace.
- 2: Each request has a trace that answers why this cost and why this long, plus metrics, logs and a dashboard.

### Reproducibility

- 0: The run cannot be repeated from the repository.
- 1: The code is public, but versions, prompts or inputs are not pinned enough to replay the run.
- 2: The public MIT repository includes pinned versions, inputs, and instructions to reproduce the run, including how to configure the model API and object storage.

### Sharing your project

- 0: The participant has not published a post or write-up about the project.
- 1: The participant published a post about the project on social media.
- 2: The participant published a detailed blog post about the project and shared a link to it on social media.

If the project is shared publicly, include the links in the submission: tell
readers what was made, how it was built or tested and what was learned; show
sample outputs and link to the repository.

## Research evaluation criteria

Five experiment criteria scored 0, 2 or 4; running on Nebius Serverless AI
and sharing the project are each worth up to 2. Maximum 24 points. (Draft —
the Research track is new and the criteria may be adjusted.)

- **Question and hypothesis** (0/2/4): a testable hypothesis and the practical decision its results inform.
- **Baseline and comparison** (0/2/4): both runs on the same inputs; the tested change isolated; confounding differences explained.
- **Executed experiment** (0/2/4): both runs shown with example media outputs from each; how the sample was chosen.
- **Measurements** (0/2/4): quality plus at least one of cost, latency or GPU memory, for each run.
- **Reproducibility and conclusions** (0/2/4): public repository with inputs or a reproducible sample, pinned settings, run instructions; conclusions that follow from the evidence and explain the limits.
- **Running the experiment on Nebius Serverless AI** (0/2): the run generated media on Nebius and identifies the Job or Endpoint used.
- **Sharing your project** (0/2): as in the Standard track.
