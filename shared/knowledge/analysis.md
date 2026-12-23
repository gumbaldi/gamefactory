---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: MCP and reverse engineering
description: Choose the smallest tool that answers the open question.
language: en
status: draft
tags: [mcp, renderdoc, debugging, reverse-engineering]
sources:
  - https://github.com/Coding-Solo/godot-mcp
  - https://github.com/slangwald/godot-mcp
  - https://github.com/ahujasid/blender-mcp
  - https://github.com/microsoft/playwright-mcp
  - https://github.com/jexerdai/RenderDoc-MCP
  - https://www.reddit.com/r/godot/comments/1q463ok/9_tools_9k_tokens_a_minimalist_observationfocused/
  - https://github.com/AssetRipper/AssetRipper
  - https://github.com/baldurk/renderdoc
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:47:22Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# MCP and reverse engineering

[Overview](../index.md) · Choose the smallest tool that answers the open question.

## When is a server worthwhile?

A skill describes the work steps. A CLI command can repeat them. MCP gives an agent access to tools and running applications. For reproducible exports, use scripts first. For questions about the current state of the editor, an MCP test is worthwhile.

| Question | Candidate | First evidence |
|---|---|---|
| Does it start the right scene? | [Coding-Solo Godot MCP](https://github.com/Coding-Solo/godot-mcp) | Start the project, find a deliberate error message in the test project, stop |
| What does the player see? | [slangwald for Godot 4.6](https://github.com/slangwald/godot-mcp) | Press a button, compare the runtime tree and screenshot before and after |
| Which objects are in the Blender editor? | [MCP for Blender](https://github.com/ahujasid/blender-mcp) | Compare selection and dimensions with the editor. Afterwards, save the batch export as a bpy script. |
| Does the web export work? | [Playwright MCP](https://github.com/microsoft/playwright-mcp) | Operate the menu, then save the same sequence as a fixed browser test. For a WebGL canvas, also output game state and image. |
| Which render pass changes the color? | [RenderDoc MCP](https://github.com/jexerdai/RenderDoc-MCP) | Open a known capture and compare the bindings of a draw call with the interface. Match the Python and RenderDoc versions. |

[Godot users report](https://www.reddit.com/r/godot/comments/1q463ok/9_tools_9k_tokens_a_minimalist_observationfocused/) both successful Claude use and setup problems. The reports refer to the project presented there, not to the individual servers in the table. For Codex and Claude, check separately whether tool discovery, invocation and results work.

## Analysis of own or shared games

1. **Reconstruct behavior.** Example: jump feel. At a constant frame rate, mark the input frame, takeoff, apex and landing. Divide frames by frames per second. Compare short and long presses five times each. Derive your own target curve from this. The measurement reveals no internal implementation.
2. **Examine assets.** If the Unity source project is lost, test [AssetRipper](https://github.com/AssetRipper/AssetRipper) on a copy of your own build. Compare a mesh and its material assignment against known originals. Exported data can lose editor information. For GLB, first [check format and textures](graphics.md).
3. **Narrow down graphics errors.** Use [RenderDoc](https://github.com/baldurk/renderdoc) to capture a faulty frame of a supported application of your own. Trace the affected pixel to the drawing call. Compare the input texture, shader, depth test and output with a good frame. If the input is already wrong, continue the search at import. For runtime costs, measure afterwards without a capture.

## Operation

Before installation, read the source and dependencies, fix the version and use an isolated project copy without keys. Prefer a local connection. Assess write access, arbitrary Python execution and external services separately. A prompt alone does not limit rights. On unexpected changes, abort and check the diff. Do not adopt foreign assets or circumvent protection mechanisms.

Keep the server if it delivers the same diagnosis faster than the script in two fresh sessions. Count setup, context consumption, failed attempts and manual corrections. [Engine selection](engines.md)
