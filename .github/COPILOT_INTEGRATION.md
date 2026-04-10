# ADO Connect - Copilot Integration Guide

## Overview

Complete Copilot agent and skill customization for ADO Connect project. These files enable intelligent code assistance, guided workflows, and project-specific guidance from Copilot.

## Files Created

### Root Level

**[`copilot-instructions.md`](../copilot-instructions.md)** (2.5 KB)
- General guidance for all ADO Connect developers
- Project conventions and code standards
- Key patterns and directory structure
- Tips for contributors
- Quick command reference

### Custom Agent

**`.github/agents/ado-connect.agent.md`** (8.5 KB)
- Expert developer agent for ADO Connect
- Deep knowledge of architecture and codebase
- API integration patterns and database operations
- Development workflows and best practices
- Debugging tips and performance tuning

**Usage:** `@ado-connect` in chat when working on code changes or complex features

### Skills (Guided Workflows)

#### **`.github/skills/ado-setup/SKILL.md`** (12 KB)
- Initial setup and configuration workflow
- Azure DevOps PAT token creation
- .env file configuration
- Database initialization
- Troubleshooting setup issues

**Usage:** `/ado-setup` when setting up project for first time

#### **`.github/skills/ado-sync/SKILL.md`** (15 KB)
- Data synchronization workflow
- Manual and scheduled syncs
- Windows Task Scheduler setup
- Monitoring and diagnostics
- Performance optimization
- Sync failure recovery

**Usage:** `/ado-sync` when running or scheduling data syncs

#### **`.github/skills/powerbi-export/SKILL.md`** (16 KB)
- Power BI integration workflow
- CSV/JSON export methods
- Dashboard creation tutorials
- DAX formulas and calculations
- Cloud publishing to Power BI Service
- Common troubleshooting

**Usage:** `/powerbi-export` when exporting data or building dashboards

#### **`.github/skills/troubleshooting/SKILL.md`** (18 KB)
- Comprehensive troubleshooting guide
- Diagnosis flowchart and checklist
- Connection issues
- Sync problems
- Database issues
- Export problems
- Performance bottlenecks
- Specific error messages with fixes
- Emergency recovery procedures

**Usage:** `/troubleshooting` when diagnosing or fixing issues

## File Structure

```
ADOConnect/
├── copilot-instructions.md              🎯 General guidance (loaded always)
│
├── .github/
│   ├── agents/
│   │   └── ado-connect.agent.md        🤖 Custom developer agent
│   │
│   └── skills/
│       ├── ado-setup/
│       │   └── SKILL.md                 ⚙️ Setup workflow
│       ├── ado-sync/
│       │   └── SKILL.md                 🔄 Sync workflow
│       ├── powerbi-export/
│       │   └── SKILL.md                 📊 Power BI workflow
│       └── troubleshooting/
│           └── SKILL.md                 🐛 Troubleshooting workflow
│
└── [existing project files...]
```

## How to Use

### For Developers

**Question about project architecture:**
```
@ado-connect: How does the sync pipeline work?
```

**Adding a new Azure DevOps field:**
```
@ado-connect: I need to add a new work item field. How should I modify the code?
```

**Quick setup reference:**
```
/ado-setup: What are the configuration steps?
```

### For Operations/Reporting

**Running sync:**
```
/ado-sync: How do I run a monthly sync?
```

**Creating dashboard:**
```
/powerbi-export: Help me create an executive dashboard
```

**Fixing issues:**
```
/troubleshooting: Sync is taking too long, how do I optimize?
```

## File Sizes & Content

| File | Size | Type | Purpose |
|------|------|------|---------|
| copilot-instructions.md | 2.5 KB | Instructions | General project guidance |
| ado-connect.agent.md | 8.5 KB | Agent | Developer context & patterns |
| ado-setup/SKILL.md | 12 KB | Skill | Initial setup workflow |
| ado-sync/SKILL.md | 15 KB | Skill | Sync operations workflow |
| powerbi-export/SKILL.md | 16 KB | Skill | Power BI integration workflow |
| troubleshooting/SKILL.md | 18 KB | Skill | Comprehensive troubleshooting |
| **Total** | **~72 KB** | Mixed | Complete Copilot integration |

## Key Features

### 1. Contextual Guidance
- Each file targets specific use cases
- Skill descriptions trigger automatic activation based on keywords
- Agent provides deep codebase knowledge without bloat

### 2. Comprehensive Coverage
- Setup through deployment covered
- Problem diagnosis and recovery workflows
- Best practices and code patterns
- Performance optimization guides

### 3. Cross-Referenced
- Skills link to each other (e.g., `/ado-sync` links to `/ado-setup`)
- Agent references skills for specialized tasks
- Instructions link to documentation files

### 4. Practical Examples
- Copy-paste commands throughout
- Step-by-step procedures
- Troubleshooting flowcharts
- Code snippets and DAX formulas

## Discovery & Activation

### How Copilot Finds These Files

**Workspace Instructions** (copilot-instructions.md)
- Always loaded and available
- Contains general project context
- Helps with any ADO Connect question

**Custom Agent** (ado-connect.agent.md)
- Activated via `@ado-connect` mention
- Loads deep codebase knowledge
- For complex development tasks

**Skills** (SKILL.md files)
- Activated via `/skill-name` command
- Triggered automatically based on description keywords
- Focus on specific workflows

### Skill Activation Keywords

| Skill | Triggers | Example |
|-------|----------|---------|
| ado-setup | "setup", "configure", "PAT token", "connect" | "How do I set up ADO connection?" |
| ado-sync | "sync", "schedule", "recurring", "refresh" | "Run daily sync" |
| powerbi-export | "Power BI", "export", "dashboard", "report" | "Create Power BI dashboard" |
| troubleshooting | "failed", "error", "debug", "slow", "issue" | "Sync is taking too long" |

## Best Practices

### When to Use What

**Use copilot-instructions.md when:**
- Learning project conventions
- Understanding directory structure
- Finding quick command reference
- New to the project

**Use @ado-connect when:**
- Making code changes
- Adding new features
- Fixing bugs
- Understanding architecture

**Use /ado-setup when:**
- First-time setup
- Configuring new instance
- Reconfiguring after reset
- Creating new PAT token

**Use /ado-sync when:**
- Running manual syncs
- Setting up scheduling
- Monitoring sync operations
- Optimizing performance

**Use /powerbi-export when:**
- Exporting data
- Creating dashboards
- Building reports
- Troubleshooting Power BI issues

**Use /troubleshooting when:**
- Diagnosing connection problems
- Fixing sync failures
- Resolving database issues
- Investigating performance

## Maintenance

### Updating Files

To update a skill or agent:

1. Edit the `.md` file in `.github/`
2. Keep frontmatter (YAML between `---`) intact
3. Update content sections
4. Verify links still work
5. Test activation keywords

### Adding New Skills

To create a new skill workflow:

1. Create new directory: `.github/skills/skill-name/`
2. Create `SKILL.md` with proper frontmatter:
   ```yaml
   ---
   name: "skill-name"
   description: "Clear description with use-when keywords"
   ---
   ```
3. Add comprehensive guide content
4. Link from other skills/agent as relevant
5. Test activation

## Integration with Documentation

These Copilot files **complement** (not replace) existing documentation:

| Type | Location | Purpose |
|------|----------|---------|
| General Setup | README.md | Full reference |
| Quick Start | GETTING_STARTED.md | Step-by-step guide |
| Power BI | POWERBI_GUIDE.md | Dashboard tutorials |
| Copilot Setup | copilot-instructions.md | Developer guidance |
| Copilot Agent | .github/agents/ | Code assistance |
| Copilot Skills | .github/skills/ | Guided workflows |

## Testing & Validation

### Verify Files Are Loaded

1. Open VS Code with ADO Connect workspace
2. Type `@` in Copilot chat → should show `ado-connect` agent
3. Type `/` in Copilot chat → should show skills:
   - `ado-setup`
   - `ado-sync`
   - `powerbi-export`
   - `troubleshooting`
4. Type regular question → should include copilot-instructions context

### Test Activation

```
✓ @ado-connect: "Show me the database schema"
  → Agent loads and explains work_items, project_metrics tables

✓ /ado-setup: "What do I need to configure?"
  → Skill provides full setup workflow

✓ /ado-sync: "How do I schedule daily syncs?"
  → Skill shows Task Scheduler and cron alternatives

✓ /powerbi-export: "Create executive dashboard"
  → Skill provides step-by-step with screenshots

✓ Troubleshooting question: "Sync reports 0 items"
  → /troubleshooting automatically suggested
```

## Summary of Contents

### copilot-instructions.md
- 📋 Project overview and tech stack
- 🏗️ Architecture and components
- 📂 Directory structure explanation
- 💡 Code conventions and patterns
- 🔧 Common development tasks
- 📚 Documentation reference

### ado-connect.agent.md
- 🎯 Agent purpose and expertise
- 📖 Detailed codebase knowledge
- 🔌 API integration details
- 💾 Database schema documentation
- 🐛 Development workflows
- ⚡ Performance considerations
- 🚀 Future improvements

### ado-setup SKILL
- ⚙️ PAT token creation (Azure DevOps)
- 📝 .env configuration
- ✅ Connection validation
- 🗄️ Database initialization
- 🆘 Setup troubleshooting

### ado-sync SKILL
- 🔄 Manual and scheduled syncs
- ⏰ Task Scheduler configuration
- 📊 Sync monitoring
- 📈 Performance optimization
- 🔧 Failure recovery

### powerbi-export SKILL
- 📥 CSV/JSON export workflows
- 🎨 Dashboard creation tutorials
- 📊 Visualization examples
- ⚡ DAX formulas
- ☁️ Cloud publishing
- 🆘 Power BI troubleshooting

### troubleshooting SKILL
- 🔍 Diagnostic flowchart
- 🌐 Connection issues
- 🔄 Sync problems
- 🗄️ Database issues
- 📦 Export issues
- ⚡ Performance bottlenecks
- 🆘 Error message decoder
- 🚨 Emergency recovery

## Next Steps

1. ✅ Files created and ready to use
2. Open VS Code with ADO Connect workspace
3. Try `@ado-connect` mention in Copilot chat
4. Try `/ado-setup` skill command
5. Share project with team → they get instant guidance

---

**Created:** April 10, 2026
**Total Coverage:** 6 comprehensive documents (~72 KB)
**Status:** ✅ Ready for immediate use
