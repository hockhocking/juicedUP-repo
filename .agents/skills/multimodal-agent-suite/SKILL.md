---
name: multimodal-agent-suite
description: Comprehensive multimodal AI capability suite for spatial reasoning, visual GUI automation, optical document compression, multi-modal video reasoning, 3D cinematic video generation, 2D stickman animation, music production, stem licensing, and ClawHub registry operations. Use when orchestrating multimodal agent workflows, visual grounding, GUI navigation, OCR compression, scripting cinematic video prompts, designing stickman animations, producing music and mixing tracks, or managing ClawHub skills.
allowed-tools: gmail skills default_api vm_shell
---
# Multimodal Agent & Creative Production Suite

A unified master framework for orchestrating multimodal AI capabilities across spatial perception, visual GUI automation, optical document compression, hierarchical video reasoning, 3D cinematic video generation, 2D animation, music production, stem licensing, and ClawHub skill registry deployment.

## Summary

This skill unites research-grade capability extraction, 2D/3D visual grounding, cross-platform UI navigation, optical context compression (DeepSeek-OCR), 3D cinematic prompt engineering (Runway Gen-3 BPM sync), 2D stickman animation storyboarding, complete music production and audio engineering, stem commerce packaging, and ClawHub registry management into an integrated execution pipeline.

## When to Use

Use this skill when:

- Performing 2D bounding-box localization (`bbox_2d` normalized to `[0, 1000]`) or 3D depth perception (SpatialRGPT / Depth Pro).
- Automating desktop/mobile GUI tasks via visual element localization, grid overlays, and multi-turn actions.
- Applying optical document context compression (DeepSeek-OCR up to 20x) or extracting structured form fields.
- Conducting abstract video reasoning (Hi-CoT) or synchronizing audio-visual narrative cues.
- Scripting 5-step cinematic animation and video packages (Runway Gen-3, Luma, Sora) with BPM synchronization and camera movement parameters.
- Generating consistent 2D stickman vector characters and visual storyboards across generative vision models.
- Producing music tracks: lyric toplines, chord progressions/modal interchange, track arrangement, synthesizer patch sound design, and audio mixing/mastering (LUFS targets).
- Packaging and metadata-tagging audio stems and licensing bundles for creator marketplaces.
- Packaging, publishing, or installing OpenClaw skills via the ClawHub registry CLI (`clawhub package`, `clawhub publish`, `clawhub install`).

## Core Multimodal Capability Modules

### 1. Spatial Perception & Visual Grounding
- **Coordinate Normalization**: Map 2D object coordinates strictly to `[0, 1000]` bounding boxes (`[ymin, xmin, ymax, xmax]`).
- **Depth Estimation**: Incorporate Depth Pro and SpatialRGPT for 3D spatial orientation, relative distance, and focal direction.

### 2. Visual Agent & Desktop/Mobile GUI Automation
- **Visual Navigation**: Map user intent to visual UI components using crop, zoom, and interactive grid coordinate overlays.
- **Stateful Task Execution**: Maintain multi-turn action history across complex web and application workflows.

### 3. Document Intelligence & Optical Compression
- **High-Density OCR**: Apply DeepSeek-OCR for optical context compression (up to 20x token reduction).
- **Structured Field Extraction**: Convert unstructured document scans into clean tabular schemas (`text`, `checkbox`, `table`, `NL2Formula`).

### 4. 3D Cinematic Video Generation & BPM Sync
- **5-Step Video Package Architecture**:
  - *Scene Concept:* Narrative thesis, emotional arc, and lighting setup.
  - *Visual Anchor Prompts:* Character consistency turnarounds, environment textures, and color palettes.
  - *Camera Movement Parameters:* Explicit camera cues (pan, tilt, pedestal, orbit, zoom, dolly) with smooth motion metrics.
  - *BPM Synchronization:* Synchronize visual cut points, scene transitions, and camera velocity to target musical tempo (BPM).
  - *Voiceover & Audio Cue Scripting:* Timed narrative narration tracks paired with visual timestamps.

### 5. 2D Stickman Character Design & Visual Storyboarding
- **Character Consistency Engine**: Maintain clean line-weight standards, facial emotion parameters, and visual accessory anchors.
- **Storyboard Sequencing**: Format multi-panel narrative arcs for explainers, educational content, and social media videos.

### 6. Music Production, Sound Design & Stem Licensing Suite
- **Topline & Lyric Writing**: Catchy hook structures, verse/chorus phrasing, and rhythmic syllabic meters.
- **Harmony & Music Theory**: Chord progression architecture, modal interchange, voice leading, and key transpositions.
- **Track Arrangement & Energy Flow**: Intro, Verse, Pre-Chorus, Drop/Chorus, Bridge, and Outro energy curve pacing.
- **Sound Design & Synthesis**: Oscillators, filter envelopes, wavetable modulation, layer detuning, and frequency separation.
- **Mixing & Mastering**: Frequency masking carving (EQ), dynamic range control (multiband compression), stereo width, headroom balance, and streaming loudness targets (-14 LUFS integrated).
- **Stem Commerce Bundling**: Package multitrack audio stems (Drums, Bass, Synths, Vocals, FX) with lossless licensing metadata.

### 7. ClawHub Skill Registry Toolchain
```bash
# 1. Initialize skill directory
mkdir -p skills/<skill-name>

# 2. Package SKILL.md and assets
clawhub package skills/<skill-name>

# 3. Publish to ClawHub registry
clawhub publish skills/<skill-name> --tag latest

# 4. Install onto agent runtime
clawhub install <skill-name>
```

## Gotchas

- **Coordinate Clamping**: Always clamp bounding boxes within the `[0, 1000]` coordinate grid.
- **BPM Mismatch**: Ensure camera movement cuts align mathematically with musical bars and beats.
- **Loudness Standards**: Avoid clipping during mastering; maintain true peak ceilings at -1.0 dBTP.
