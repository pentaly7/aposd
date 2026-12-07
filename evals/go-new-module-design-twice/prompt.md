---
tags: [aposd, new-module]
max_turns: 50
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

new app: add rate limiting to the api — each API key gets at most 100 requests per minute, over that return 429. we run 3 instances behind a load balancer.

Input files: internal/api/server.go
