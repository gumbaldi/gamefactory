---
type: Knowledge Concept
scope: shared
learner_id: null
topic_id: null
title: Engines for Codex and Claude
description: What matters is the path from a change to a verifiable game.
language: en
status: draft
tags: [godot, unity, unreal, bevy, phaser]
sources:
  - https://github.com/godotengine/godot
  - https://github.com/phaserjs/phaser
  - https://github.com/bevyengine/bevy
  - https://unity.com/products/unity-personal
  - https://github.com/CoplayDev/unity-mcp
  - https://www.unrealengine.com/en-US/license
  - https://www.reddit.com/r/Unity3D/comments/1tdex9f/has_anyone_actually_been_using_unity_ai_curious/
  - https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html
  - https://github.com/godot-gdunit-labs/gdUnit4
generated:
  by: OpenAI Codex
  at: 2026-12-21T15:47:46Z
verified: []
last_reviewed: null
freshness: fast-moving
---

# Engines for Codex and Claude

[Overview](../index.md) · What matters is the path from a change to a verifiable game.

## Decision by game type

| Engine | Cost model | Good choice for | Effort with agents |
|---|---|---|---|
| [Godot 4](https://github.com/godotengine/godot) + GDScript | MIT | Standard for small teams, 2D and 3D | Scripts and text scenes in the diff, CLI for import and test. Check resource references after the editor import. |
| [Phaser](https://github.com/phaserjs/phaser) + TypeScript | MIT | Fast 2D browser games | Check small changes directly in the browser. A canvas needs explicit state output for precise tests. |
| [Bevy](https://github.com/bevyengine/bevy) + Rust | MIT or Apache-2.0 | Code-centered simulations | Type checking and system tests help with refactoring. Factor in compile times and your own editor tools. |
| [Unity Personal](https://unity.com/products/unity-personal) + C# | Proprietary, free when the conditions are met | Existing Unity content, C# teams | Test [Unity MCP](https://github.com/CoplayDev/unity-mcp) for editor actions. Validate prefabs and references with editor tools. |
| [Unreal Engine](https://www.unrealengine.com/en-US/license) | Proprietary, possible revenue share | Demanding 3D production with suitable hardware | Keep rules in C++ and data. Check Blueprint and material changes in the editor with images. |

The priority follows from cost, readable changes and testability. There is no controlled performance comparison of the models here. A [Unity thread from May 2026](https://www.reddit.com/r/Unity3D/comments/1tdex9f/has_anyone_actually_been_using_unity_ai_curious/) describes MCP together with project-specific instructions. That argues for a pilot test with an existing Unity project. Before publication, check the current license terms again.

## Godot as starting point

Record the engine version. Start from the project folder with the editor installed. Match the [CLI reference](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html) with the local version.

```sh
godot --version
godot --headless --path . --import
godot --headless --path . --quit-after 120
```

The second run only checks the start over a few frames. Also evaluate the error output. For real assertions, choose a framework that matches the engine, e.g. [GdUnit4](https://github.com/godot-gdunit-labs/gdUnit4). For light, input, sound and performance, additionally start a graphical target build.

## Same experiment for two favorites

Build a door with a key, sound and saved state. Then change the key's location and, in a fresh session, add a second door. Use the same requirements, hardware, time limit and reference images. For each agent and engine, count the time to the first playable build, manual editor interventions, faulty references and lost requirements. Compare only candidates with a working target build and a passed [acceptance check](agenten.md). In a tie, choose the simpler installation.
