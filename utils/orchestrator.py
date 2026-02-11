"""
Email Marketing Automation Orchestrator
Intelligent system that automates campaign creation, testing, sending, and optimization
"""
import asyncio
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from enum import Enum
import json
import re

# Local imports
import sys
sys.path.append('/home/claude/email_marketing_system')

from config.settings import config, SpamFilterRules
from templates.email_templates import (
    EmailTemplate, CampaignType, get_templates_by_type, get_template_by_id
)
from utils.segmentation import (
    AudienceSegment, SegmentationEngine, get_segment_by_id, SegmentPriority
)
from utils.ab_testing import ABTest, ABTestEngine, TestMetric, TestElement
from api.mailchimp_client import EmailMarketingService, MailchimpError


class CampaignPhase(Enum):
    DRAFT = "draft"
    CONTENT_READY = "content_ready"
    TESTING = "testing"
    APPROVED = "approved"
    SCHEDULED = "scheduled"
    SENDING = "sending"
    SENT = "sent"
    ANALYZING = "analyzing"
    COMPLETED = "completed"


@dataclass
class CampaignContext:
    """Context for personalizing email content"""
    company_name: str
    logo_url: str
    physical_address: str
    unsubscribe_url: str = "{{unsubscribe_url}}"
    preferences_url: str = "{{preferences_url}}"
    dashboard_url: str = "{{dashboard_url}}"
    
    # Dynamic content
    custom_fields: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AutomatedCampaign:
    """Complete automated campaign configuration"""
    campaign_id: str
    name: str
    campaign_type: CampaignType
    template: EmailTemplate
    segments: List[AudienceSegment]
    context: CampaignContext
    
    # A/B Test config
    ab_test: Optional[ABTest] = None
    test_winner_subject: Optional[str] = None
    
    # Scheduling
    scheduled_time: Optional[datetime] = None
    timezone: str = "UTC"
    
    # Status
    phase: CampaignPhase = CampaignPhase.DRAFT
    created_at: datetime = field(default_factory=datetime.utcnow)
    sent_at: Optional[datetime] = None
    
    # Performance
    sends: int = 0
    opens: int = 0
    clicks: int = 0
    conversions: int = 0
    revenue: float = 0.0


class SpamChecker:
    """
    Check email content for spam triggers
    """
    
    def __init__(self, rules: SpamFilterRules = None):
        self.rules = rules or config.spam_filter
    
    def check_content(self, subject: str, body: str) -> Dict:
        """
        Check email content for spam triggers
        Returns score and list of issues
        """
        issues = []
        score = 100  # Start with perfect score
        
        combined_text = f"{subject} {body}"
        
        # Check blocked words
        for word in self.rules.blocked_words:
            if word.lower() in combined_text.lower():
                issues.append(f"Contains spam trigger word: '{word}'")
                score -= 10
        
        # Check caps percentage
        if combined_text:
            caps_count = sum(1 for c in combined_text if c.isupper())
            caps_ratio = caps_count / len(combined_text)
            if caps_ratio > self.rules.max_caps_percentage:
                issues.append(f"Too many capital letters ({caps_ratio:.0%})")
                score -= 15
        
        # Check exclamation marks in subject
        exclamation_count = subject.count('!')
        if exclamation_count > self.rules.max_exclamation_marks:
            issues.append(f"Too many exclamation marks in subject ({exclamation_count})")
            score -= 10
        
        # Check emoji count
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "\U0001F1E0-\U0001F1FF"
            "]+", 
            flags=re.UNICODE
        )
        emoji_count = len(emoji_pattern.findall(combined_text))
        if emoji_count > self.rules.max_emoji_count:
            issues.append(f"Too many emojis ({emoji_count})")
            score -= 5
        
        # Check link count
        link_pattern = re.compile(r'https?://[^\s<>"]+|www\.[^\s<>"]+')
        link_count = len(link_pattern.findall(body))
        if link_count > self.rules.max_links_count:
            issues.append(f"Too many links ({link_count})")
            score -= 10
        
        # Check subject line length
        if len(subject) > 60:
            issues.append(f"Subject line too long ({len(subject)} chars, recommended <60)")
            score -= 5
        elif len(subject) < 10:
            issues.append(f"Subject line too short ({len(subject)} chars)")
            score -= 5
        
        return {
            "score": max(0, score),
            "passed": score >= 70,
            "issues": issues,
            "recommendations": self._get_recommendations(issues),
        }
    
    def _get_recommendations(self, issues: List[str]) -> List[str]:
        """Generate recommendations based on issues"""
        recommendations = []
        
        if any("spam trigger" in i for i in issues):
            recommendations.append("Replace spam trigger words with more natural language")
        
        if any("capital letters" in i for i in issues):
            recommendations.append("Use sentence case instead of ALL CAPS")
        
        if any("exclamation" in i for i in issues):
            recommendations.append("Use periods instead of exclamation marks")
        
        if any("emoji" in i for i in issues):
            recommendations.append("Limit emojis to 1-2 per email")
        
        if any("links" in i for i in issues):
            recommendations.append("Consolidate links and remove unnecessary ones")
        
        return recommendations


class ContentPersonalizer:
    """
    Personalize email content with dynamic tokens
    """
    
    def __init__(self, context: CampaignContext):
        self.context = context
    
    def personalize(self, template: str, subscriber_data: Dict = None) -> str:
        """
        Replace personalization tokens with actual values
        """
        content = template
        
        # Context replacements
        context_tokens = {
            "{{company_name}}": self.context.company_name,
            "{{logo_url}}": self.context.logo_url,
            "{{physical_address}}": self.context.physical_address,
            "{{unsubscribe_url}}": self.context.unsubscribe_url,
            "{{preferences_url}}": self.context.preferences_url,
            "{{dashboard_url}}": self.context.dashboard_url,
        }
        
        for token, value in context_tokens.items():
            content = content.replace(token, value)
        
        # Custom fields
        for key, value in self.context.custom_fields.items():
            content = content.replace(f"{{{{{key}}}}}", str(value))
        
        # Subscriber data (if provided)
        if subscriber_data:
            for key, value in subscriber_data.items():
                content = content.replace(f"{{{{{key}}}}}", str(value))
        
        return content


class SendTimeOptimizer:
    """
    Optimize email send times based on engagement data
    """
    
    def __init__(self):
        self.send_times = config.send_time
    
    def get_optimal_time(self, 
                         industry: str = None,
                         timezone: str = "UTC",
                         historical_data: Dict = None) -> datetime:
        """
        Calculate optimal send time
        """
        # Get industry-specific times or defaults
        times = self.send_times.industry_times.get(
            industry, 
            {"hours": self.send_times.default_send_hours, 
             "days": self.send_times.default_send_days}
        )
        
        # If historical data provided, use best performing hour
        if historical_data and "best_hour" in historical_data:
            best_hour = historical_data["best_hour"]
        else:
            # Use middle of optimal hours range
            best_hour = times["hours"][len(times["hours"]) // 2]
        
        # Find next optimal day
        now = datetime.utcnow()
        days_ahead = 1
        
        for i in range(7):
            future_day = (now + timedelta(days=i)).weekday()
            if future_day in times["days"]:
                days_ahead = i
                break
        
        # Calculate optimal datetime
        optimal_date = now.date() + timedelta(days=days_ahead)
        optimal_time = datetime.combine(optimal_date, datetime.min.time().replace(hour=best_hour))
        
        return optimal_time


class EmailAutomationOrchestrator:
    """
    Main orchestrator for automated email marketing
    """
    
    def __init__(self, 
                 context: CampaignContext,
                 mailchimp_api_key: str = None,
                 mailchimp_server: str = None):
        self.context = context
        self.spam_checker = SpamChecker()
        self.personalizer = ContentPersonalizer(context)
        self.send_optimizer = SendTimeOptimizer()
        self.segmentation_engine = SegmentationEngine()
        self.ab_test_engine = ABTestEngine()
        
        # Mailchimp service (lazy init)
        self._mailchimp: Optional[EmailMarketingService] = None
        self._mc_api_key = mailchimp_api_key
        self._mc_server = mailchimp_server
        
        # Campaign storage
        self.campaigns: Dict[str, AutomatedCampaign] = {}
    
    async def _get_mailchimp(self) -> EmailMarketingService:
        if self._mailchimp is None:
            self._mailchimp = EmailMarketingService(
                api_key=self._mc_api_key,
                server_prefix=self._mc_server
            )
        return self._mailchimp
    
    async def close(self):
        if self._mailchimp:
            await self._mailchimp.close()
    
    # ==========================================
    # CAMPAIGN CREATION
    # ==========================================
    
    async def create_campaign(self,
                              name: str,
                              campaign_type: CampaignType,
                              template_id: str = None,
                              segment_ids: List[str] = None,
                              enable_ab_test: bool = True,
                              schedule_time: datetime = None) -> AutomatedCampaign:
        """
        Create an automated campaign
        """
        # Get template
        if template_id:
            template = get_template_by_id(template_id)
        else:
            templates = get_templates_by_type(campaign_type)
            template = templates[0] if templates else None
        
        if not template:
            raise ValueError(f"No template found for campaign type: {campaign_type}")
        
        # Get segments
        segments = []
        if segment_ids:
            for seg_id in segment_ids:
                segment = get_segment_by_id(seg_id)
                if segment:
                    segments.append(segment)
        else:
            # Auto-select segments based on campaign type
            segments = self.segmentation_engine.get_priority_segments_for_campaign(
                campaign_type.value
            )
        
        # Create campaign
        campaign_id = f"campaign_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        campaign = AutomatedCampaign(
            campaign_id=campaign_id,
            name=name,
            campaign_type=campaign_type,
            template=template,
            segments=segments,
            context=self.context,
            scheduled_time=schedule_time,
        )
        
        # Create A/B test if enabled and template has multiple subjects
        if enable_ab_test and len(template.subject_lines) > 1:
            campaign.ab_test = self.ab_test_engine.create_test(
                name=f"Subject Test - {name}",
                campaign_id=campaign_id,
                test_element=TestElement.SUBJECT_LINE,
                variants=[
                    {"name": f"Subject {i+1}", "content": {"subject": subj}}
                    for i, subj in enumerate(template.subject_lines[:3])
                ],
                primary_metric=TestMetric.OPEN_RATE,
            )
        
        # Validate content
        validation = self._validate_campaign(campaign)
        if not validation["passed"]:
            print(f"Warning: Campaign validation issues: {validation['issues']}")
        
        campaign.phase = CampaignPhase.CONTENT_READY
        self.campaigns[campaign_id] = campaign
        
        return campaign
    
    def _validate_campaign(self, campaign: AutomatedCampaign) -> Dict:
        """Validate campaign content"""
        issues = []
        
        # Spam check each subject line
        for subject in campaign.template.subject_lines:
            personalized_subject = self.personalizer.personalize(subject)
            spam_result = self.spam_checker.check_content(
                personalized_subject,
                campaign.template.html_body
            )
            if not spam_result["passed"]:
                issues.extend(spam_result["issues"])
        
        # Check required fields
        required_tokens = ["{{unsubscribe_url}}", "{{physical_address}}"]
        for token in required_tokens:
            if token not in campaign.template.html_body:
                issues.append(f"Missing required token: {token}")
        
        return {
            "passed": len(issues) == 0,
            "issues": issues,
        }
    
    # ==========================================
    # CAMPAIGN EXECUTION
    # ==========================================
    
    async def run_ab_test(self, campaign_id: str, list_id: str) -> Dict:
        """
        Run A/B test for a campaign
        """
        campaign = self.campaigns.get(campaign_id)
        if not campaign or not campaign.ab_test:
            return {"error": "Campaign or A/B test not found"}
        
        campaign.phase = CampaignPhase.TESTING
        mailchimp = await self._get_mailchimp()
        
        # Create test campaigns for each variant
        test_campaigns = []
        for variant in campaign.ab_test.variants:
            subject = variant.content.get("subject", campaign.template.subject_lines[0])
            personalized_subject = self.personalizer.personalize(subject)
            personalized_body = self.personalizer.personalize(campaign.template.html_body)
            
            try:
                mc_campaign = await mailchimp.create_and_send_campaign(
                    list_id=list_id,
                    subject=personalized_subject,
                    html_content=personalized_body,
                    from_name=campaign.context.company_name,
                    reply_to="hello@example.com",
                    preview_text=campaign.template.preview_text,
                )
                test_campaigns.append({
                    "variant_id": variant.variant_id,
                    "mailchimp_id": mc_campaign["id"],
                })
            except MailchimpError as e:
                return {"error": f"Failed to create test campaign: {e.message}"}
        
        return {
            "status": "testing",
            "test_campaigns": test_campaigns,
            "test_duration_hours": campaign.ab_test.test_duration_hours,
        }
    
    async def finalize_ab_test(self, campaign_id: str) -> Dict:
        """
        Finalize A/B test and select winner
        """
        campaign = self.campaigns.get(campaign_id)
        if not campaign or not campaign.ab_test:
            return {"error": "Campaign or A/B test not found"}
        
        results = self.ab_test_engine.analyze_test(campaign.ab_test.test_id)
        
        if results.get("winner"):
            # Get winning subject
            for variant in campaign.ab_test.variants:
                if variant.variant_id == results["winner"]:
                    campaign.test_winner_subject = variant.content.get("subject")
                    break
            
            campaign.phase = CampaignPhase.APPROVED
        
        return results
    
    async def send_campaign(self,
                            campaign_id: str,
                            list_id: str,
                            segment_id: str = None,
                            schedule: bool = False) -> Dict:
        """
        Send or schedule the final campaign
        """
        campaign = self.campaigns.get(campaign_id)
        if not campaign:
            return {"error": "Campaign not found"}
        
        mailchimp = await self._get_mailchimp()
        
        # Use winning subject or first subject
        subject = campaign.test_winner_subject or campaign.template.subject_lines[0]
        personalized_subject = self.personalizer.personalize(subject)
        personalized_body = self.personalizer.personalize(campaign.template.html_body)
        
        # Determine send time
        send_time = None
        if schedule:
            send_time = campaign.scheduled_time or self.send_optimizer.get_optimal_time()
        
        try:
            mc_campaign = await mailchimp.create_and_send_campaign(
                list_id=list_id,
                subject=personalized_subject,
                html_content=personalized_body,
                from_name=campaign.context.company_name,
                reply_to="hello@example.com",
                preview_text=campaign.template.preview_text,
                segment_id=segment_id,
                send_now=not schedule,
                schedule_time=send_time,
            )
            
            campaign.phase = CampaignPhase.SCHEDULED if schedule else CampaignPhase.SENDING
            if not schedule:
                campaign.sent_at = datetime.utcnow()
            
            return {
                "status": "scheduled" if schedule else "sending",
                "mailchimp_campaign_id": mc_campaign["id"],
                "scheduled_time": send_time.isoformat() if send_time else None,
            }
            
        except MailchimpError as e:
            return {"error": f"Failed to send campaign: {e.message}"}
    
    # ==========================================
    # PERFORMANCE TRACKING
    # ==========================================
    
    async def get_campaign_performance(self, 
                                        campaign_id: str,
                                        mailchimp_campaign_id: str) -> Dict:
        """
        Get campaign performance metrics
        """
        campaign = self.campaigns.get(campaign_id)
        mailchimp = await self._get_mailchimp()
        
        try:
            report = await mailchimp.reports.get_campaign_report(mailchimp_campaign_id)
            
            # Update campaign stats
            if campaign:
                campaign.sends = report.get("emails_sent", 0)
                campaign.opens = report.get("opens", {}).get("opens_total", 0)
                campaign.clicks = report.get("clicks", {}).get("clicks_total", 0)
            
            # Calculate performance vs targets
            industry = "all_industries"
            benchmarks = config.performance.industry_benchmarks.get(industry, {})
            
            open_rate = report.get("opens", {}).get("open_rate", 0)
            click_rate = report.get("clicks", {}).get("click_rate", 0)
            
            target_open = benchmarks.get("open_rate", 0.21) * config.performance.open_rate_multiplier
            target_click = benchmarks.get("click_rate", 0.027) * config.performance.click_rate_multiplier
            
            return {
                "campaign_id": campaign_id,
                "mailchimp_id": mailchimp_campaign_id,
                "metrics": {
                    "sends": report.get("emails_sent", 0),
                    "opens": report.get("opens", {}).get("opens_total", 0),
                    "unique_opens": report.get("opens", {}).get("unique_opens", 0),
                    "open_rate": open_rate,
                    "clicks": report.get("clicks", {}).get("clicks_total", 0),
                    "unique_clicks": report.get("clicks", {}).get("unique_subscriber_clicks", 0),
                    "click_rate": click_rate,
                    "unsubscribes": report.get("unsubscribed", 0),
                    "bounces": report.get("bounces", {}).get("hard_bounces", 0),
                    "abuse_reports": report.get("abuse_reports", 0),
                },
                "vs_targets": {
                    "open_rate": {
                        "actual": f"{open_rate:.1%}",
                        "target": f"{target_open:.1%}",
                        "met": open_rate >= target_open,
                    },
                    "click_rate": {
                        "actual": f"{click_rate:.1%}",
                        "target": f"{target_click:.1%}",
                        "met": click_rate >= target_click,
                    },
                },
                "industry_comparison": {
                    "open_rate_vs_avg": f"{((open_rate / benchmarks.get('open_rate', 0.21)) - 1) * 100:+.1f}%",
                    "click_rate_vs_avg": f"{((click_rate / benchmarks.get('click_rate', 0.027)) - 1) * 100:+.1f}%",
                },
            }
            
        except MailchimpError as e:
            return {"error": f"Failed to get performance: {e.message}"}
    
    # ==========================================
    # AUTOMATION WORKFLOWS
    # ==========================================
    
    async def create_welcome_automation(self, list_id: str) -> Dict:
        """
        Create complete welcome email automation
        """
        templates = get_templates_by_type(CampaignType.WELCOME)
        campaigns = []
        
        for template in templates:
            campaign = await self.create_campaign(
                name=f"Welcome - {template.template_id}",
                campaign_type=CampaignType.WELCOME,
                template_id=template.template_id,
                enable_ab_test=False,  # Usually don't A/B test welcome series
            )
            campaigns.append({
                "campaign_id": campaign.campaign_id,
                "delay_hours": template.send_delay_hours,
                "subject": template.subject_lines[0],
            })
        
        return {
            "automation_type": "welcome_series",
            "list_id": list_id,
            "emails": campaigns,
            "total_duration_hours": sum(c["delay_hours"] for c in campaigns),
        }
    
    async def create_abandoned_cart_automation(self, list_id: str) -> Dict:
        """
        Create abandoned cart recovery automation
        """
        templates = get_templates_by_type(CampaignType.ABANDONED_CART)
        campaigns = []
        
        for template in templates:
            campaign = await self.create_campaign(
                name=f"Cart Recovery - {template.template_id}",
                campaign_type=CampaignType.ABANDONED_CART,
                template_id=template.template_id,
                segment_ids=["abandoned_cart_1hr", "abandoned_cart_24hr"],
            )
            campaigns.append({
                "campaign_id": campaign.campaign_id,
                "delay_hours": template.send_delay_hours,
                "trigger": "cart_abandoned",
            })
        
        return {
            "automation_type": "abandoned_cart",
            "list_id": list_id,
            "emails": campaigns,
            "recovery_window_hours": 72,
        }


# ==========================================
# EXAMPLE USAGE
# ==========================================

async def example_automation():
    """Example of using the automation orchestrator"""
    
    # Setup context
    context = CampaignContext(
        company_name="Acme Inc",
        logo_url="https://example.com/logo.png",
        physical_address="123 Business St, City, State 12345",
        custom_fields={
            "support_email": "support@acme.com",
            "website_url": "https://acme.com",
        }
    )
    
    # Initialize orchestrator
    orchestrator = EmailAutomationOrchestrator(context=context)
    
    try:
        # Create a promotional campaign
        campaign = await orchestrator.create_campaign(
            name="Summer Sale 2024",
            campaign_type=CampaignType.PROMOTION,
            enable_ab_test=True,
        )
        
        print(f"Created campaign: {campaign.campaign_id}")
        print(f"A/B Test: {campaign.ab_test.test_id if campaign.ab_test else 'None'}")
        print(f"Segments: {[s.name for s in campaign.segments]}")
        
        # Create welcome automation
        welcome = await orchestrator.create_welcome_automation(list_id="your_list_id")
        print(f"Welcome automation: {len(welcome['emails'])} emails")
        
    finally:
        await orchestrator.close()

if __name__ == "__main__":
    asyncio.run(example_automation())
