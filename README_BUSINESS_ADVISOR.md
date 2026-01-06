# 🎯 Business Advisor Team - Quick Start

**Your AI-powered business advisory team is ready!** 4 specialized personas with web research capabilities.

## 👥 Meet Your Team

```
💡 DELIBERATION LAYER (Strategic Thinking)
├── 🎯 The Strategist → Strategic planning, market analysis, competitive positioning
└── ⚙️ The Operator  → Execution planning, resource allocation, project management

🚀 ACTION LAYER (Execution & Research)
├── 🎨 The Creative   → Content creation, copywriting, marketing campaigns
└── 🔍 The Researcher → Market intelligence, web research, competitive analysis
```

## ⚡ Quick Start

### 1. Strategic Planning
```bash
python -m src.business_advisor_cli \
  --challenge "Should we pivot from B2C to B2B?" \
  --focus strategy \
  --turns 20 \
  --web-research \
  --export
```

### 2. Marketing Campaign
```bash
python -m src.business_advisor_cli \
  --challenge "Create Q1 2025 LinkedIn content strategy" \
  --focus marketing \
  --turns 15 \
  --export
```

### 3. Market Research
```bash
python -m src.business_advisor_cli \
  --challenge "Analyze AI agent market trends 2024-2025" \
  --focus research \
  --web-research \
  --export
```

### 4. Full Team Consultation
```bash
python -m src.business_advisor_cli \
  --challenge "Launch new SaaS product for solopreneurs" \
  --focus full \
  --topology hierarchical \
  --turns 25 \
  --web-research \
  --memory \
  --export
```

## 🌐 Web Research Capabilities

**✅ Built-in (Always Available)**:
- `WebSearch` - Real-time web search via Brave
- `WebFetch` - Direct webpage content extraction

**🔌 MCP Integration (Optional)**:
- `Puppeteer MCP` - Advanced browser automation
- `Brave Search MCP` - Enhanced search capabilities
- `Browserbase MCP` - Cloud browser automation

**📊 Research Sources**:
- Competitor websites & pricing
- Review platforms (G2, Capterra)
- Social sentiment (Reddit, Twitter)
- Industry reports & news
- Technical documentation

## 🎭 Team Focus Areas

| Focus | Team Composition | Use Case |
|-------|------------------|----------|
| `strategy` | Strategist + Researcher + Operator | Strategic planning, market entry, competitive strategy |
| `marketing` | Creative + Researcher + Strategist | Campaigns, content, brand development |
| `execution` | Operator + Strategist + Creative | Implementation planning, project delivery |
| `research` | Researcher + Strategist | Market intelligence, competitive analysis |
| `full` | All 4 personas | Comprehensive consultations |

## 📋 CLI Options

```bash
--challenge, -c      Your business challenge
--focus              strategy|marketing|execution|research|full
--topology           hierarchical|mesh|star (default: hierarchical)
--turns, -n          Max consultation turns (default: 15)
--web-research       Enable web research capabilities
--memory             Enable cross-session memory
--export, -e         Export consultation report
--provider           anthropic|ollama
--model              sonnet, opus, llama3.2, etc.
```

## 🔀 Recommended Workflows

### Product Launch
```
Strategist → Define opportunity
Researcher → Validate market assumptions
Strategist → Refine strategy
Operator → Create execution plan
Creative → Develop messaging
```

### Marketing Campaign
```
Strategist → Define goals & audience
Researcher → Analyze competitors
Creative → Generate campaign concepts
Operator → Create publication calendar
```

### Market Entry
```
Researcher → Deep market analysis
Strategist → Develop positioning
Creative → Market-specific messaging
Operator → Go-to-market plan
```

## 📖 Full Documentation

See `BUSINESS_ADVISOR_GUIDE.md` for:
- Detailed persona descriptions
- Complete workflow examples
- Advanced features
- MCP server setup
- Best practices

## 🚀 What You Get

**The Strategist** produces:
- Strategic recommendations with ROI projections
- SWOT analysis & competitive positioning
- Risk assessments with mitigation plans
- Financial forecasts & scenario planning

**The Operator** produces:
- Project plans with timelines & milestones
- Resource allocation breakdowns
- Process workflows & automation strategies
- KPIs & success metrics

**The Creative** produces:
- Email subject lines & body copy
- Landing page copy & CTAs
- Social media content series
- Ad copy variations for A/B testing
- Brand messaging frameworks

**The Researcher** produces:
- Competitive analysis reports
- Market research summaries
- Customer sentiment analysis
- Pricing intelligence
- Technology evaluations

All with **source citations** and **confidence scoring**!

## 💡 Pro Tips

1. **Be specific**: "Launch SaaS" → "Launch AI project management tool for solo founders"
2. **Use web research for current data**: Always add `--web-research` for latest market intel
3. **Enable memory for projects**: Add `--memory` for multi-session continuity
4. **Export reports**: Use `--export` to generate shareable documentation
5. **Adjust turns based on complexity**: 10-15 for quick, 20-30 for deep analysis

## 🛠️ Installation Status

✅ **Implemented**:
- 4 specialized business personas
- Web research engine with credibility scoring
- Business advisor CLI
- Comprehensive documentation

⏳ **Integration Pending**:
- Full orchestrator integration (use existing swarm_cli as template)
- MCP server setup (optional, for advanced browser automation)

## 🎬 Ready to Start?

```bash
# Your first consultation
python -m src.business_advisor_cli \
  --challenge "YOUR_CHALLENGE_HERE" \
  --web-research \
  --export
```

---

**Questions?** See `BUSINESS_ADVISOR_GUIDE.md` for complete documentation.

**Need help?** Check existing swarm examples in `src/swarm_cli.py`
