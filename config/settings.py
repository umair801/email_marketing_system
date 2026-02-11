"""
Email Marketing Automation System - Configuration
Supports GDPR, CAN-SPAM compliance with Mailchimp integration
"""
import os
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum

class ComplianceRegion(Enum):
    GDPR = "gdpr"  # EU
    CAN_SPAM = "can_spam"  # US
    CASL = "casl"  # Canada
    CCPA = "ccpa"  # California

@dataclass
class MailchimpConfig:
    api_key: str = field(default_factory=lambda: os.getenv("MAILCHIMP_API_KEY", ""))
    server_prefix: str = field(default_factory=lambda: os.getenv("MAILCHIMP_SERVER", "us1"))
    
    @property
    def base_url(self) -> str:
        return f"https://{self.server_prefix}.api.mailchimp.com/3.0"
    
    # Rate limits (Mailchimp Marketing API)
    requests_per_second: int = 10
    max_batch_size: int = 500
    max_concurrent_requests: int = 10

@dataclass
class ComplianceConfig:
    """Email compliance thresholds to maintain sender reputation"""
    max_bounce_rate: float = 0.02  # 2%
    max_complaint_rate: float = 0.001  # 0.1%
    max_unsubscribe_rate: float = 0.005  # 0.5%
    
    # Unsubscribe handling
    unsubscribe_process_hours: int = 0  # Immediate
    honor_global_unsubscribe: bool = True
    
    # GDPR specific
    require_double_optin: bool = True
    data_retention_days: int = 1095  # 3 years
    
    # Physical address requirement (CAN-SPAM)
    physical_address: str = "Your Company, 123 Business St, City, State 12345"

@dataclass
class ABTestConfig:
    """A/B Testing framework configuration"""
    min_sample_size: int = 1000
    confidence_level: float = 0.95
    test_duration_hours: int = 4
    winner_criteria: str = "open_rate"  # open_rate, click_rate, conversion_rate
    
    # Test split ratios
    control_percentage: float = 0.5
    variant_percentage: float = 0.5

@dataclass
class SendTimeOptimization:
    """Optimal send times by industry (UTC)"""
    default_send_hours: List[int] = field(default_factory=lambda: [9, 10, 14, 15])
    default_send_days: List[int] = field(default_factory=lambda: [1, 2, 3, 4])  # Mon-Thu
    
    # Industry-specific optimal times
    industry_times: Dict[str, Dict] = field(default_factory=lambda: {
        "b2b": {"hours": [9, 10, 11], "days": [1, 2, 3]},
        "ecommerce": {"hours": [10, 14, 20], "days": [0, 4, 5]},
        "saas": {"hours": [10, 11, 14], "days": [1, 2, 3, 4]},
        "media": {"hours": [8, 9, 18], "days": [0, 1, 2, 3, 4, 5, 6]},
    })

@dataclass
class SpamFilterRules:
    """Spam trigger avoidance rules"""
    blocked_words: List[str] = field(default_factory=lambda: [
        "free money", "act now", "limited time", "winner", "congratulations",
        "click here", "urgent", "100% free", "no obligation", "risk-free",
        "order now", "buy now", "call now", "apply now", "don't delete",
        "this isn't spam", "not spam", "million dollars", "extra cash"
    ])
    
    max_caps_percentage: float = 0.20  # Max 20% caps
    max_exclamation_marks: int = 1
    max_emoji_count: int = 2
    required_text_to_image_ratio: float = 0.6  # 60% text minimum
    max_links_count: int = 5

@dataclass
class PerformanceTargets:
    """KPI targets relative to industry averages"""
    open_rate_multiplier: float = 1.30  # Industry avg + 30%
    click_rate_multiplier: float = 1.50  # Industry avg + 50%
    
    # Industry average baselines (2024 benchmarks)
    industry_benchmarks: Dict[str, Dict] = field(default_factory=lambda: {
        "all_industries": {"open_rate": 0.213, "click_rate": 0.027},
        "ecommerce": {"open_rate": 0.156, "click_rate": 0.022},
        "saas": {"open_rate": 0.218, "click_rate": 0.032},
        "b2b": {"open_rate": 0.195, "click_rate": 0.028},
        "media": {"open_rate": 0.223, "click_rate": 0.045},
        "education": {"open_rate": 0.286, "click_rate": 0.043},
    })

# Global configuration instance
class Config:
    mailchimp = MailchimpConfig()
    compliance = ComplianceConfig()
    ab_test = ABTestConfig()
    send_time = SendTimeOptimization()
    spam_filter = SpamFilterRules()
    performance = PerformanceTargets()

config = Config()
