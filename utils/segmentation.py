"""
Audience Segmentation Strategy
Dynamic segments based on behavioral, demographic, and engagement data
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from datetime import datetime, timedelta

class SegmentPriority(Enum):
    CRITICAL = 1  # Abandoned carts, high-value churning
    HIGH = 2      # Active buyers, engaged subscribers
    MEDIUM = 3    # Regular subscribers, occasional buyers
    LOW = 4       # Cold leads, low engagement

class EngagementLevel(Enum):
    HIGHLY_ENGAGED = "highly_engaged"      # Opens 80%+, clicks 40%+
    ENGAGED = "engaged"                     # Opens 40-80%, clicks 20-40%
    PASSIVE = "passive"                     # Opens 10-40%, clicks 5-20%
    DISENGAGED = "disengaged"              # Opens <10%, clicks <5%
    INACTIVE = "inactive"                   # No opens in 90+ days

class CustomerLifecycle(Enum):
    NEW_SUBSCRIBER = "new_subscriber"       # <30 days
    ONBOARDING = "onboarding"              # 30-90 days, <3 purchases
    ACTIVE = "active"                       # Regular engagement/purchases
    AT_RISK = "at_risk"                     # Declining engagement
    CHURNED = "churned"                     # No activity 90+ days
    WIN_BACK = "win_back"                   # Was churned, showing interest

@dataclass
class SegmentCondition:
    """Single condition for segment membership"""
    field: str
    operator: str  # eq, neq, gt, gte, lt, lte, contains, not_contains, in, not_in
    value: Any
    
    def to_mailchimp_condition(self) -> Dict:
        operator_map = {
            "eq": "is",
            "neq": "not",
            "gt": "greater",
            "gte": "greater",
            "lt": "less",
            "lte": "less",
            "contains": "contains",
            "not_contains": "notcontain",
            "in": "is",
            "not_in": "not"
        }
        return {
            "field": self.field,
            "op": operator_map.get(self.operator, "is"),
            "value": self.value
        }

@dataclass
class AudienceSegment:
    """Complete segment definition"""
    segment_id: str
    name: str
    description: str
    priority: SegmentPriority
    conditions: List[SegmentCondition]
    condition_match: str = "all"  # all = AND, any = OR
    auto_update: bool = True
    send_frequency_days: int = 7  # Minimum days between sends
    
    # Performance tracking
    estimated_size: int = 0
    avg_open_rate: float = 0.0
    avg_click_rate: float = 0.0
    
    def to_mailchimp_segment(self) -> Dict:
        return {
            "name": self.name,
            "options": {
                "match": self.condition_match,
                "conditions": [c.to_mailchimp_condition() for c in self.conditions]
            }
        }

# ==========================================
# BEHAVIORAL SEGMENTS
# ==========================================

BEHAVIORAL_SEGMENTS = [
    AudienceSegment(
        segment_id="abandoned_cart_1hr",
        name="Abandoned Cart - 1 Hour",
        description="Users who abandoned cart within the last hour",
        priority=SegmentPriority.CRITICAL,
        conditions=[
            SegmentCondition("cart_abandoned", "eq", True),
            SegmentCondition("cart_abandoned_at", "gte", "1 hour ago"),
            SegmentCondition("purchase_completed", "eq", False),
        ],
        send_frequency_days=0,  # Can send immediately
    ),
    
    AudienceSegment(
        segment_id="abandoned_cart_24hr",
        name="Abandoned Cart - 24 Hours",
        description="Users who abandoned cart 24 hours ago without purchase",
        priority=SegmentPriority.CRITICAL,
        conditions=[
            SegmentCondition("cart_abandoned", "eq", True),
            SegmentCondition("cart_abandoned_at", "gte", "24 hours ago"),
            SegmentCondition("cart_abandoned_at", "lt", "48 hours ago"),
            SegmentCondition("purchase_completed", "eq", False),
        ],
        send_frequency_days=0,
    ),
    
    AudienceSegment(
        segment_id="high_value_customers",
        name="High-Value Customers (VIP)",
        description="Customers with LTV in top 20% or 5+ purchases",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("total_spent", "gte", 500),
            SegmentCondition("purchase_count", "gte", 3),
        ],
        condition_match="any",
        send_frequency_days=3,
    ),
    
    AudienceSegment(
        segment_id="frequent_buyers",
        name="Frequent Buyers",
        description="Customers who purchased 2+ times in last 30 days",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("purchases_last_30_days", "gte", 2),
        ],
        send_frequency_days=5,
    ),
    
    AudienceSegment(
        segment_id="browse_abandoners",
        name="Browse Abandoners",
        description="Viewed products but didn't add to cart",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("products_viewed_last_7_days", "gte", 3),
            SegmentCondition("cart_items_count", "eq", 0),
            SegmentCondition("last_purchase_date", "lt", "30 days ago"),
        ],
        send_frequency_days=3,
    ),
    
    AudienceSegment(
        segment_id="repeat_viewers",
        name="Repeat Product Viewers",
        description="Viewed same product 3+ times",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("product_view_count_max", "gte", 3),
        ],
        send_frequency_days=2,
    ),
]

# ==========================================
# ENGAGEMENT-BASED SEGMENTS
# ==========================================

ENGAGEMENT_SEGMENTS = [
    AudienceSegment(
        segment_id="highly_engaged",
        name="Highly Engaged Subscribers",
        description="Opens 80%+ of emails, clicks frequently",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("email_open_rate", "gte", 0.80),
            SegmentCondition("email_click_rate", "gte", 0.40),
            SegmentCondition("emails_received_last_90_days", "gte", 5),
        ],
        send_frequency_days=3,
    ),
    
    AudienceSegment(
        segment_id="engaged_non_buyers",
        name="Engaged Non-Buyers",
        description="High email engagement but no purchases",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("email_open_rate", "gte", 0.50),
            SegmentCondition("purchase_count", "eq", 0),
            SegmentCondition("subscriber_days", "gte", 30),
        ],
        send_frequency_days=5,
    ),
    
    AudienceSegment(
        segment_id="declining_engagement",
        name="Declining Engagement (At Risk)",
        description="Open rate dropped 50%+ in last 30 days",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("engagement_trend", "eq", "declining"),
            SegmentCondition("open_rate_change_30d", "lte", -0.50),
        ],
        send_frequency_days=7,
    ),
    
    AudienceSegment(
        segment_id="passive_subscribers",
        name="Passive Subscribers",
        description="Low engagement but still opening occasionally",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("email_open_rate", "gte", 0.10),
            SegmentCondition("email_open_rate", "lt", 0.40),
            SegmentCondition("last_email_open", "gte", "30 days ago"),
        ],
        send_frequency_days=10,
    ),
    
    AudienceSegment(
        segment_id="inactive_90_days",
        name="Inactive 90+ Days",
        description="No email opens or site visits in 90 days",
        priority=SegmentPriority.LOW,
        conditions=[
            SegmentCondition("last_email_open", "lt", "90 days ago"),
            SegmentCondition("last_site_visit", "lt", "90 days ago"),
        ],
        send_frequency_days=30,
    ),
    
    AudienceSegment(
        segment_id="re_engaged",
        name="Recently Re-engaged",
        description="Was inactive but opened email in last 7 days",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("was_inactive", "eq", True),
            SegmentCondition("last_email_open", "gte", "7 days ago"),
        ],
        send_frequency_days=3,
    ),
]

# ==========================================
# LIFECYCLE SEGMENTS
# ==========================================

LIFECYCLE_SEGMENTS = [
    AudienceSegment(
        segment_id="new_subscribers_24hr",
        name="New Subscribers (24 Hours)",
        description="Subscribed in the last 24 hours",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("subscribed_at", "gte", "24 hours ago"),
        ],
        send_frequency_days=0,
    ),
    
    AudienceSegment(
        segment_id="new_subscribers_7_days",
        name="New Subscribers (7 Days)",
        description="Subscribed in the last 7 days, completed welcome series",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("subscribed_at", "gte", "7 days ago"),
            SegmentCondition("welcome_series_completed", "eq", True),
        ],
        send_frequency_days=2,
    ),
    
    AudienceSegment(
        segment_id="first_purchase",
        name="First-Time Buyers",
        description="Made first purchase in last 7 days",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("purchase_count", "eq", 1),
            SegmentCondition("first_purchase_date", "gte", "7 days ago"),
        ],
        send_frequency_days=3,
    ),
    
    AudienceSegment(
        segment_id="second_purchase_potential",
        name="Second Purchase Potential",
        description="One purchase, optimal window for repeat",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("purchase_count", "eq", 1),
            SegmentCondition("first_purchase_date", "gte", "14 days ago"),
            SegmentCondition("first_purchase_date", "lt", "45 days ago"),
        ],
        send_frequency_days=5,
    ),
    
    AudienceSegment(
        segment_id="loyal_customers",
        name="Loyal Customers",
        description="5+ purchases, subscribed 6+ months",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("purchase_count", "gte", 5),
            SegmentCondition("subscriber_days", "gte", 180),
        ],
        send_frequency_days=5,
    ),
    
    AudienceSegment(
        segment_id="churning_customers",
        name="Churning Customers",
        description="Previously active, no purchase in 60 days",
        priority=SegmentPriority.CRITICAL,
        conditions=[
            SegmentCondition("purchase_count", "gte", 2),
            SegmentCondition("last_purchase_date", "lt", "60 days ago"),
            SegmentCondition("last_purchase_date", "gte", "120 days ago"),
        ],
        send_frequency_days=7,
    ),
]

# ==========================================
# DEMOGRAPHIC SEGMENTS
# ==========================================

DEMOGRAPHIC_SEGMENTS = [
    AudienceSegment(
        segment_id="location_us",
        name="United States",
        description="Subscribers located in the US",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("country", "eq", "US"),
        ],
        send_frequency_days=7,
    ),
    
    AudienceSegment(
        segment_id="location_eu",
        name="European Union (GDPR)",
        description="Subscribers in EU countries - GDPR compliant messaging",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("country", "in", ["DE", "FR", "IT", "ES", "NL", "BE", "AT", "PL", "SE", "DK", "FI", "IE", "PT", "GR", "CZ", "RO", "HU", "SK", "BG", "HR", "SI", "LT", "LV", "EE", "CY", "LU", "MT"]),
        ],
        send_frequency_days=7,
    ),
    
    AudienceSegment(
        segment_id="mobile_users",
        name="Mobile Users",
        description="Primarily opens emails on mobile",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("primary_device", "eq", "mobile"),
        ],
        send_frequency_days=7,
    ),
    
    AudienceSegment(
        segment_id="business_hours_openers",
        name="Business Hours Openers",
        description="Typically opens emails 9am-5pm",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("preferred_open_hour", "gte", 9),
            SegmentCondition("preferred_open_hour", "lte", 17),
        ],
        send_frequency_days=7,
    ),
]

# ==========================================
# PRODUCT INTEREST SEGMENTS
# ==========================================

PRODUCT_SEGMENTS = [
    AudienceSegment(
        segment_id="category_interest",
        name="Category Interest - {{category}}",
        description="Viewed or purchased from specific category",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("interested_categories", "contains", "{{category}}"),
        ],
        send_frequency_days=5,
    ),
    
    AudienceSegment(
        segment_id="price_sensitive",
        name="Price Sensitive",
        description="Primarily purchases sale items",
        priority=SegmentPriority.MEDIUM,
        conditions=[
            SegmentCondition("sale_purchase_ratio", "gte", 0.70),
            SegmentCondition("purchase_count", "gte", 2),
        ],
        send_frequency_days=5,
    ),
    
    AudienceSegment(
        segment_id="premium_shoppers",
        name="Premium Shoppers",
        description="High average order value",
        priority=SegmentPriority.HIGH,
        conditions=[
            SegmentCondition("average_order_value", "gte", 150),
            SegmentCondition("purchase_count", "gte", 2),
        ],
        send_frequency_days=5,
    ),
]

# ==========================================
# SEGMENT REGISTRY
# ==========================================

ALL_SEGMENTS = {
    "behavioral": BEHAVIORAL_SEGMENTS,
    "engagement": ENGAGEMENT_SEGMENTS,
    "lifecycle": LIFECYCLE_SEGMENTS,
    "demographic": DEMOGRAPHIC_SEGMENTS,
    "product": PRODUCT_SEGMENTS,
}

def get_all_segments() -> List[AudienceSegment]:
    """Get all segments as flat list"""
    segments = []
    for category_segments in ALL_SEGMENTS.values():
        segments.extend(category_segments)
    return segments

def get_segments_by_priority(priority: SegmentPriority) -> List[AudienceSegment]:
    """Get segments filtered by priority"""
    return [s for s in get_all_segments() if s.priority == priority]

def get_segment_by_id(segment_id: str) -> Optional[AudienceSegment]:
    """Get segment by ID"""
    for segment in get_all_segments():
        if segment.segment_id == segment_id:
            return segment
    return None


class SegmentationEngine:
    """
    Dynamic segmentation engine for real-time audience classification
    """
    
    def __init__(self, segments: List[AudienceSegment] = None):
        self.segments = segments or get_all_segments()
        self._segment_cache: Dict[str, List[str]] = {}  # segment_id -> user_ids
    
    def evaluate_user(self, user_data: Dict) -> List[AudienceSegment]:
        """
        Evaluate which segments a user belongs to
        Returns list of matching segments sorted by priority
        """
        matching_segments = []
        
        for segment in self.segments:
            if self._user_matches_segment(user_data, segment):
                matching_segments.append(segment)
        
        # Sort by priority (lower number = higher priority)
        matching_segments.sort(key=lambda s: s.priority.value)
        return matching_segments
    
    def _user_matches_segment(self, user_data: Dict, segment: AudienceSegment) -> bool:
        """Check if user matches all/any segment conditions"""
        results = []
        
        for condition in segment.conditions:
            field_value = user_data.get(condition.field)
            match = self._evaluate_condition(field_value, condition)
            results.append(match)
        
        if segment.condition_match == "all":
            return all(results)
        else:  # "any"
            return any(results)
    
    def _evaluate_condition(self, field_value: Any, condition: SegmentCondition) -> bool:
        """Evaluate a single condition"""
        if field_value is None:
            return False
        
        operators = {
            "eq": lambda a, b: a == b,
            "neq": lambda a, b: a != b,
            "gt": lambda a, b: a > b,
            "gte": lambda a, b: a >= b,
            "lt": lambda a, b: a < b,
            "lte": lambda a, b: a <= b,
            "contains": lambda a, b: b in a if hasattr(a, '__contains__') else False,
            "not_contains": lambda a, b: b not in a if hasattr(a, '__contains__') else True,
            "in": lambda a, b: a in b if hasattr(b, '__contains__') else False,
            "not_in": lambda a, b: a not in b if hasattr(b, '__contains__') else True,
        }
        
        op_func = operators.get(condition.operator)
        if op_func:
            try:
                return op_func(field_value, condition.value)
            except Exception:
                return False
        return False
    
    def get_priority_segments_for_campaign(self, campaign_type: str) -> List[AudienceSegment]:
        """Get recommended segments for a campaign type"""
        recommendations = {
            "welcome": ["new_subscribers_24hr", "new_subscribers_7_days"],
            "nurture": ["engaged_non_buyers", "second_purchase_potential", "passive_subscribers"],
            "promotion": ["high_value_customers", "frequent_buyers", "price_sensitive"],
            "re_engagement": ["declining_engagement", "inactive_90_days", "churning_customers"],
            "abandoned_cart": ["abandoned_cart_1hr", "abandoned_cart_24hr", "browse_abandoners"],
        }
        
        segment_ids = recommendations.get(campaign_type, [])
        return [s for s in self.segments if s.segment_id in segment_ids]
