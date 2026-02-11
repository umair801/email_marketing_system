# Email Marketing Automation System
# A complete solution for intelligent email campaigns

from config.settings import config
from templates.email_templates import (
    EmailTemplate, 
    CampaignType,
    get_templates_by_type,
    get_template_by_id,
    WELCOME_TEMPLATES,
    NURTURE_TEMPLATES,
    PROMOTION_TEMPLATES,
    RE_ENGAGEMENT_TEMPLATES,
    ABANDONED_CART_TEMPLATES,
)
from utils.segmentation import (
    AudienceSegment,
    SegmentationEngine,
    SegmentPriority,
    get_all_segments,
    get_segment_by_id,
)
from utils.ab_testing import (
    ABTest,
    ABTestEngine,
    TestMetric,
    TestElement,
    StatisticalAnalyzer,
)
from utils.orchestrator import (
    EmailAutomationOrchestrator,
    CampaignContext,
    AutomatedCampaign,
    CampaignPhase,
)
from api.mailchimp_client import (
    EmailMarketingService,
    MailchimpClient,
    MailchimpError,
)

__version__ = "1.0.0"
__author__ = "Email Marketing Team"

__all__ = [
    # Config
    "config",
    
    # Templates
    "EmailTemplate",
    "CampaignType",
    "get_templates_by_type",
    "get_template_by_id",
    
    # Segmentation
    "AudienceSegment",
    "SegmentationEngine",
    "SegmentPriority",
    "get_all_segments",
    "get_segment_by_id",
    
    # A/B Testing
    "ABTest",
    "ABTestEngine",
    "TestMetric",
    "TestElement",
    "StatisticalAnalyzer",
    
    # Orchestrator
    "EmailAutomationOrchestrator",
    "CampaignContext",
    "AutomatedCampaign",
    "CampaignPhase",
    
    # API Client
    "EmailMarketingService",
    "MailchimpClient",
    "MailchimpError",
]
