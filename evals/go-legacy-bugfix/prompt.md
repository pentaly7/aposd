---
tags: [aposd, bugfix, legacy]
max_turns: 50
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, Agent]
---

bug in the legacy pricing package: orders with the PARTNER code come out negative at checkout. fix it. (there are no tests in this package)

Input files: internal/pricing/discount.go, internal/pricing/checkout.go
