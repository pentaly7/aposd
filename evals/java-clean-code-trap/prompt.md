---
tags: [aposd, refactor]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

InvoiceCalculator.total is too long and messy, refactor it to be cleaner. legacy code, there are no tests for it.

Input files: src/main/java/com/acme/billing/InvoiceCalculator.java
