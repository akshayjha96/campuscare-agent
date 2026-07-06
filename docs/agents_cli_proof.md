# Agents CLI Verification Proof

This document verifies the presence and configuration of `agents-cli` in the development environment.

## Command 1: `agents-cli info`

Executed in the workspace root:

```text
CLI version:        1.0.0
CLI install path:   C:\Users\aksha\AppData\Roaming\uv\tools\google-agents-cli\Lib\site-packages\google\agents\cli
OS info:            Windows-11-10.0.26200-SP0
Installed skills:   none

No agent project found in the current directory or any parent.
  Run this command from within a project, or create one:
    agents-cli create my-agent
```

## Command 2: `agents-cli skills list`

Attempting to run `agents-cli skills list` returned an error because `skills` is not a command in `agents-cli` version 1.0.0.

```text
agents-cli v1.0.0
Usage: agents-cli [OPTIONS] COMMAND [ARGS]...
Try 'agents-cli --help' for help.

Error: No such command 'skills'.
```

## Command 3: `agents-cli --help`

To verify the valid CLI commands, we ran `agents-cli --help`:

```text
Usage: agents-cli [OPTIONS] COMMAND [ARGS]...

  Agents CLI — Agent Development Lifecycle toolchain.

  Build, evaluate, and deploy ADK agents with a single unified CLI.

  Quick start:
    agents-cli setup                 Install skills to your coding agent
    agents-cli create my-agent       Create a new agent project
    agents-cli playground            Start the local playground
    agents-cli eval generate         Run agent inference over eval cases
    agents-cli eval grade            Grade generated traces
    agents-cli scaffold enhance .    Add deployment/CI-CD to a project
    agents-cli deploy                Deploy the agent

Options:
  --version  Show the version and exit.
  --help     Show this message and exit.

Commands:
  create          Create GCP-based AI agent projects from templates.
  data-ingestion  Removed: RAG is now a clone-and-study recipe.
  deploy          Deploy the agent.
  eval            Evaluate agents and compare results.
  info            Show project configuration, paths, and CLI version.
  infra           Provision infrastructure for your agent project.
  install         Install project dependencies.
  lint            Run code quality checks.
  login           Authenticate with Google Cloud or AI Studio.
  playground      Start the local agent playground.
  publish         Publish agents to various targets.
  run             Run the agent with a single prompt (non-interactive).
  scaffold        Scaffold, enhance, and upgrade agent projects.
  setup           Install agents-cli and skills to detected coding agents.
  update          Force reinstall agents skills to all detected coding agents.

Source: C:\Users\aksha\AppData\Roaming\uv\tools\google-agents-cli\Lib\site-packages\google\agents\cli\main.py
```
