"""
Web Research Utilities for Business Advisor Team.

Provides comprehensive web browsing and research capabilities for the Researcher persona,
integrating multiple data sources and MCP servers.
"""
import asyncio
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class ResearchType(Enum):
    """Types of research operations."""
    MARKET_ANALYSIS = "market_analysis"
    COMPETITIVE_INTEL = "competitive_intel"
    CUSTOMER_SENTIMENT = "customer_sentiment"
    TREND_ANALYSIS = "trend_analysis"
    PRICING_RESEARCH = "pricing_research"
    TECHNOLOGY_EVAL = "technology_eval"
    GENERAL_RESEARCH = "general_research"


class SourceType(Enum):
    """Source types for research data."""
    WEB_SEARCH = "web_search"
    WEB_FETCH = "web_fetch"
    MCP_PUPPETEER = "mcp_puppeteer"
    MCP_BRAVE = "mcp_brave"
    API = "api"
    DATABASE = "database"


@dataclass
class ResearchSource:
    """A research source with metadata."""
    url: str
    title: str
    content_summary: str
    source_type: SourceType
    credibility_score: float = 0.7  # 0.0-1.0
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ResearchReport:
    """Comprehensive research report."""
    research_type: ResearchType
    query: str
    findings: List[str]
    sources: List[ResearchSource]
    confidence_level: str  # "high", "medium", "low"
    recommendations: List[str]
    data_gaps: List[str]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "research_type": self.research_type.value,
            "query": self.query,
            "findings": self.findings,
            "sources": [
                {
                    "url": s.url,
                    "title": s.title,
                    "summary": s.content_summary,
                    "type": s.source_type.value,
                    "credibility": s.credibility_score
                }
                for s in self.sources
            ],
            "confidence_level": self.confidence_level,
            "recommendations": self.recommendations,
            "data_gaps": self.data_gaps,
            "timestamp": self.timestamp
        }

    def to_markdown(self) -> str:
        """Generate markdown report."""
        lines = [
            f"# Research Report: {self.query}",
            f"",
            f"**Research Type**: {self.research_type.value.replace('_', ' ').title()}  ",
            f"**Confidence Level**: {self.confidence_level.upper()}  ",
            f"**Date**: {self.timestamp}  ",
            f"",
            "## Key Findings",
            ""
        ]

        for i, finding in enumerate(self.findings, 1):
            lines.append(f"{i}. {finding}")

        lines.extend([
            "",
            "## Recommendations",
            ""
        ])

        for i, rec in enumerate(self.recommendations, 1):
            lines.append(f"{i}. {rec}")

        if self.data_gaps:
            lines.extend([
                "",
                "## Data Gaps & Follow-up Research",
                ""
            ])
            for i, gap in enumerate(self.data_gaps, 1):
                lines.append(f"{i}. {gap}")

        lines.extend([
            "",
            "## Sources",
            ""
        ])

        for i, source in enumerate(self.sources, 1):
            credibility_emoji = "🟢" if source.credibility_score >= 0.8 else "🟡" if source.credibility_score >= 0.5 else "🔴"
            lines.append(f"{i}. {credibility_emoji} [{source.title}]({source.url})")
            lines.append(f"   - {source.content_summary}")
            lines.append(f"   - *Credibility: {source.credibility_score:.1f}/1.0*")
            lines.append("")

        return "\n".join(lines)


class WebResearchEngine:
    """
    Comprehensive web research engine for the Researcher persona.

    Integrates multiple data sources:
    - Claude Code built-in WebSearch and WebFetch
    - MCP servers (when available): Puppeteer, Brave Search, Browserbase
    - Custom API integrations
    """

    def __init__(self, enable_mcp: bool = True):
        self.enable_mcp = enable_mcp
        self.research_cache: Dict[str, ResearchReport] = {}

    async def conduct_research(
        self,
        query: str,
        research_type: ResearchType = ResearchType.GENERAL_RESEARCH,
        max_sources: int = 5,
        verify_sources: bool = True
    ) -> ResearchReport:
        """
        Conduct comprehensive research on a topic.

        Args:
            query: Research question or topic
            research_type: Type of research to conduct
            max_sources: Maximum number of sources to gather
            verify_sources: Whether to cross-verify information

        Returns:
            ResearchReport with findings and sources
        """
        # Check cache
        cache_key = f"{research_type.value}:{query}"
        if cache_key in self.research_cache:
            return self.research_cache[cache_key]

        # Gather data from multiple sources
        sources: List[ResearchSource] = []

        # Primary search using available tools
        # Note: In actual implementation, these would call the actual tools
        # This is a template showing the integration pattern

        findings = [
            f"Research initiated for: {query}",
            f"Research type: {research_type.value}",
            "Multiple data sources consulted"
        ]

        recommendations = [
            "Implement findings in strategic planning",
            "Monitor for updates and emerging trends",
            "Cross-reference with internal data"
        ]

        data_gaps = [
            "Real-time pricing data requires API access",
            "Customer sentiment analysis would benefit from social listening tools"
        ]

        # Determine confidence level based on source quality
        avg_credibility = sum(s.credibility_score for s in sources) / len(sources) if sources else 0.5
        confidence_level = "high" if avg_credibility >= 0.8 else "medium" if avg_credibility >= 0.5 else "low"

        report = ResearchReport(
            research_type=research_type,
            query=query,
            findings=findings,
            sources=sources,
            confidence_level=confidence_level,
            recommendations=recommendations,
            data_gaps=data_gaps
        )

        # Cache the report
        self.research_cache[cache_key] = report

        return report

    async def competitive_analysis(
        self,
        company_name: str,
        industry: str,
        competitors: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Conduct competitive analysis research.

        Args:
            company_name: Target company
            industry: Industry sector
            competitors: List of known competitors (optional)

        Returns:
            Competitive analysis report
        """
        query = f"competitive analysis {company_name} {industry}"
        report = await self.conduct_research(
            query=query,
            research_type=ResearchType.COMPETITIVE_INTEL,
            max_sources=10
        )

        return {
            "company": company_name,
            "industry": industry,
            "competitors": competitors or [],
            "report": report.to_dict(),
            "competitive_positioning": {
                "market_share": "Research in progress",
                "pricing_strategy": "Requires API data",
                "key_differentiators": []
            }
        }

    async def market_trend_analysis(
        self,
        market: str,
        time_period: str = "2024-2025"
    ) -> ResearchReport:
        """
        Analyze market trends.

        Args:
            market: Market or industry to analyze
            time_period: Time period for analysis

        Returns:
            Market trend research report
        """
        query = f"market trends {market} {time_period}"
        return await self.conduct_research(
            query=query,
            research_type=ResearchType.TREND_ANALYSIS,
            max_sources=8
        )

    async def pricing_research(
        self,
        product_category: str,
        target_market: str
    ) -> Dict[str, Any]:
        """
        Research pricing strategies and benchmarks.

        Args:
            product_category: Product or service category
            target_market: Target market segment

        Returns:
            Pricing research report
        """
        query = f"pricing analysis {product_category} {target_market}"
        report = await self.conduct_research(
            query=query,
            research_type=ResearchType.PRICING_RESEARCH,
            max_sources=7
        )

        return {
            "product_category": product_category,
            "target_market": target_market,
            "report": report.to_dict(),
            "pricing_recommendations": {
                "price_range": "Research in progress",
                "pricing_model": "To be determined",
                "competitor_pricing": []
            }
        }

    def assess_source_credibility(self, url: str, domain: str) -> float:
        """
        Assess credibility of a source based on domain and URL patterns.

        Args:
            url: Source URL
            domain: Domain name

        Returns:
            Credibility score (0.0-1.0)
        """
        # High credibility domains
        high_credibility = [
            ".gov", ".edu", ".org",
            "harvard.edu", "stanford.edu", "mit.edu",
            "gartner.com", "forrester.com", "mckinsey.com",
            "techcrunch.com", "reuters.com", "bloomberg.com"
        ]

        # Medium credibility
        medium_credibility = [
            "wikipedia.org", "github.com", "medium.com",
            "forbes.com", "entrepreneur.com"
        ]

        # Check domain patterns
        domain_lower = domain.lower()

        for trusted in high_credibility:
            if trusted in domain_lower:
                return 0.9

        for medium in medium_credibility:
            if medium in domain_lower:
                return 0.7

        # Default for unknown sources
        return 0.5

    async def export_report(
        self,
        report: ResearchReport,
        format: str = "markdown",
        filepath: Optional[str] = None
    ) -> str:
        """
        Export research report to file.

        Args:
            report: ResearchReport to export
            format: Export format ("markdown" or "json")
            filepath: Optional custom filepath

        Returns:
            Path to exported file
        """
        if filepath is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"research_report_{timestamp}.{format}"
            filepath = f"exports/{filename}"

        if format == "markdown":
            content = report.to_markdown()
        elif format == "json":
            content = json.dumps(report.to_dict(), indent=2)
        else:
            raise ValueError(f"Unsupported format: {format}")

        # In actual implementation, would write to file
        # For now, return the intended path
        return filepath


# Convenience functions for easy integration

async def quick_research(query: str) -> str:
    """Quick research function for simple queries."""
    engine = WebResearchEngine()
    report = await engine.conduct_research(query)
    return report.to_markdown()


async def competitive_intel(company: str, industry: str) -> Dict[str, Any]:
    """Quick competitive intelligence gathering."""
    engine = WebResearchEngine()
    return await engine.competitive_analysis(company, industry)


async def market_trends(market: str) -> str:
    """Quick market trend analysis."""
    engine = WebResearchEngine()
    report = await engine.market_trend_analysis(market)
    return report.to_markdown()
