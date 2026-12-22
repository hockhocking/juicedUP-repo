---
name: google-stitch-integration
description: End-to-end framework for Google Stitch (stitch.withgoogle.com) UI/UX design workflows, MCP integration, prompt ideation, DESIGN.md design system sync, production code export (React, Next.js, Tailwind, Flutter), and automated visual QA vibe checks. Use when connecting to the Stitch MCP server, generating UI layouts from prompts, syncing design tokens, exporting components, or auditing visual fidelity and accessibility.
---
# Google Stitch Integration Suite

Master framework and operational pipeline for Google Stitch (stitch.withgoogle.com). Unifies MCP toolchain connectivity, 4-part prompt ideation, DESIGN.md design system synchronization, production code transpilation (React, Next.js, Tailwind CSS), and automated visual vibe check validation.

## Summary

This master skill consolidates the entire Google Stitch lifecycle: environment configuration, prompt-to-layout generation, design token synchronization, component-level code export, and multi-viewport accessibility auditing.

## When to Use

Use this skill when:

- Connecting AI agents, IDEs (Claude Code, Cursor, Windsurf, Antigravity), or Google AI Studio to the Google Stitch MCP server.
- Writing initial screen generation prompts, overcoming blank-canvas friction, or iterating on UI components using UX keywords.
- Creating, extracting, or synchronizing project-level `DESIGN.md` design tokens across multi-screen workspaces.
- Transpiling Stitch HTML/CSS exports into production-ready React Server Components, Next.js App Router layouts, and Tailwind CSS.
- Conducting automated visual side-by-side QA, design token audits, and WCAG accessibility vibe checks.

## 1. Google Stitch MCP Setup & Connectivity

The Google Stitch platform provides a Model Context Protocol (MCP) server for programmatic design generation and inspection.

### Endpoint & Authentication

- **Remote MCP Endpoint**: `https://stitch.googleapis.com/mcp`
- **Transport**: HTTP / SSE
- **Authentication Header**: `X-Goog-Api-Key: <STITCH_API_KEY>`
- **API Key Generation**: Navigate to `stitch.withgoogle.com` -> Profile -> Stitch settings -> API keys -> Create key.

### Client Connection Configurations

- **Claude Code**:
  ```bash
  claude mcp add stitch --transport http https://stitch.googleapis.com/mcp --header "X-Goog-Api-Key: YOUR_API_KEY" -s user
  ```

- **Cursor / Antigravity / OpenCode (`mcp.json`)**:
  ```json
  {
    "mcpServers": {
      "stitch": {
        "url": "https://stitch.googleapis.com/mcp",
        "headers": {
          "Accept": "application/json",
          "X-Goog-Api-Key": "YOUR_API_KEY"
        }
      }
    }
  }
  ```

- **Stitch Skills CLI**:
  ```bash
  npx @google-labs/stitch-skills install --scope project --target antigravity
  ```

### Core MCP Tools Reference

- `create_project`: Initializes a workspace container for related screens.
- `list_projects`: Lists existing projects and metadata.
- `get_project`: Retrieves project details, screen IDs, and active design system.
- `generate_screen_from_text`: Creates UI layouts based on structured functional prompts.
- `edit_screens`: Applies iterative modifications to existing layouts.
- `generate_variants`: Generates visual alternatives (A/B options) for a screen.
- `get_screen`: Fetches screen HTML, CSS tokens, and render metadata.
- `list_screens`: Retrieves all screen IDs within a project.
- `create_design_system_from_design_md`: Parses a local `DESIGN.md` file into Stitch design tokens.
- `apply_design_system`: Enforces typography, palette, and component styles across project screens.

## 2. 4-Part Prompt Ideation & Canvas Navigation

### Initial Prompt Recipe

Craft initial screen generation prompts using four structured elements:

1. **Idea**: Define the core application category and role (e.g., SaaS analytics dashboard, mobile checkout flow).
2. **Theme**: Visual aesthetic and mood (e.g., modern glassmorphism, high-contrast dark mode, brutalist monochrome).
3. **Content**: Key functional copy, hero headlines, mandatory widgets, and calls to action.
4. **Image (Optional)**: Wireframe reference or visual anchor to ground layout structure.

### Single-Change Component Iteration Formula

Apply the "One Major Change at a Time" rule to prevent layout degradation:

1. Select target screen -> Click **Edit** -> Click **Add to Chat**.
2. Structure the prompt with three components:
   - **Target Element**: Identify the exact component (e.g., pricing table middle card, hero CTA).
   - **Specific Visual Instruction**: Describe precise spatial or dimensional adjustments (e.g., increase container height, add drop shadow).
   - **UI/UX Keywords**: Use standard industry terminology (e.g., visual hierarchy, elevation, padding, whitespace, focal point).

### Canvas Navigation Hotkeys

- **Selection Tool (`V`)**: Select, inspect, and drag screens or components.
- **Pan Tool (`H`)**: Navigate across large canvas spaces with drag-based panning.
- **Cycle Screens (`Ctrl + Left/Right` or `Cmd + Left/Right`)**: Center and focus previous/next screen.
- **Shortcut Cheatsheet (`?`)**: Display all available hotkeys.

## 3. DESIGN.md Specification Standard & Token Sync

Maintain a project-level `DESIGN.md` in the repository root to ensure visual consistency:

### DESIGN.md Schema Structure

1. **Brand Identity & Aesthetic Tone**: Theme mood, elevation levels, border radius standards.
2. **Color Palette & Semantic Tokens**:
   - Backgrounds (canvas, surface, elevated surface).
   - Brand Accents (primary, secondary, interactive hover states).
   - Content & Text (primary foreground, muted text, captions).
   - Feedback States (success, warning, destructive, info).
3. **Typography Hierarchy**: Font families, type scale (Display 36px+, H1 30px, H2 24px, Body 16px, Caption 12px), line heights.
4. **Component Rules**: Button padding/radii, card surface blurs, form control focus rings.

### Design System Sync Workflow

1. Author or extract tokens from a live URL using Stitch.
2. Call `create_design_system_from_design_md` to register the design system.
3. Call `apply_design_system` to retroactively align existing project screens.
4. Export tokens into `tailwind.config.js` and CSS custom properties (`:root { --background: ... }`).

## 4. Production Code Transpilation Pipeline

Convert exported Stitch HTML/CSS payloads into modular frontend code:

### Next.js App Router Structure

```
src/
├── app/
│   ├── (marketing)/
│   │   ├── page.tsx          # Landing/Hero screen
│   │   └── layout.tsx
│   └── (dashboard)/
│       ├── overview/page.tsx # Dashboard screen
│       └── settings/page.tsx # Settings screen
├── components/
│   ├── ui/                   # Primitives (Button, Input, Card, Badge)
│   └── layout/               # Header, Sidebar, Footer, Navigation
└── types/                    # TypeScript interfaces for API props
```

### Transpilation Steps

1. **Isolate Layout Blocks**: Break monolithic HTML into reusable primitives (`/components/ui/`) and compound views.
2. **Tailwind Normalization**: Map arbitrary pixel styles to standard Tailwind classes (`w-96`, `mt-4`) and replace SVG placeholders with `lucide-react` icons.
3. **State & Interactivity**: Add `'use client';` annotations to interactive elements and bind state hooks (Zustand, React Hook Form, TanStack Query).
4. **Hydration & Image Optimization**: Replace `<img>` with `next/image` and guard client-only values against SSR hydration mismatches.

## 5. Visual Vibe Check & WCAG Accessibility Audit

### 4-Step Verification Protocol

1. **Visual Side-by-Side**: Compare rendered preview against Stitch canvas render across macro layout (grid wrapping), micro spacing (padding/gaps), and surface depth (shadows/blur).
2. **Design Token Audit**: Verify all styles map to `DESIGN.md` tokens; eliminate unauthorized arbitrary hex values (e.g., `bg-[#123456]`).
3. **Responsive Resilience**: Test viewport scaling across Mobile (375px), Tablet (768px), and Desktop (1280px+ with `max-w-7xl mx-auto`).
4. **Accessibility (WCAG)**: Verify text contrast ratios (4.5:1 for normal text, 3:1 for large text), interactive focus states, and ARIA attributes.

### Vibe Check Issue Classification

- **Critical**: Broken responsive layouts, overlapping text, missing interactive click targets -> Immediate layout restructure.
- **Moderate**: Token drift, inconsistent border radii -> Replace with `DESIGN.md` utility tokens.
- **Minor**: Sub-pixel padding variance, subtle shadow mismatch -> Fine-tune Tailwind classes.

## Gotchas & Best Practices

- **One Change at a Time**: Iteratively generating 5 focused prompt modifications yields far higher fidelity than one complex multi-part prompt.
- **Root Token Grounding**: Always update `DESIGN.md` first before triggering screen regenerations to keep the AI model aligned.
- **Component Modularization**: Avoid generating single-file monolithic React components; separate UI primitives from data-fetching containers.
