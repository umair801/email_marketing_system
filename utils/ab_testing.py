"""
A/B Testing Framework for Email Campaigns
Statistical significance testing, winner selection, and automated optimization
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
from datetime import datetime, timedelta
import math
import random
import hashlib
import json

class TestStatus(Enum):
    DRAFT = "draft"
    RUNNING = "running"
    COMPLETED = "completed"
    WINNER_SELECTED = "winner_selected"
    CANCELLED = "cancelled"

class TestMetric(Enum):
    OPEN_RATE = "open_rate"
    CLICK_RATE = "click_rate"
    CONVERSION_RATE = "conversion_rate"
    REVENUE_PER_EMAIL = "revenue_per_email"
    UNSUBSCRIBE_RATE = "unsubscribe_rate"

class TestElement(Enum):
    SUBJECT_LINE = "subject_line"
    PREVIEW_TEXT = "preview_text"
    SEND_TIME = "send_time"
    FROM_NAME = "from_name"
    CTA_TEXT = "cta_text"
    CTA_COLOR = "cta_color"
    CONTENT = "content"
    LAYOUT = "layout"

@dataclass
class Variant:
    """Single variant in an A/B test"""
    variant_id: str
    name: str
    content: Dict[str, Any]  # Element being tested
    
    # Results
    sends: int = 0
    opens: int = 0
    clicks: int = 0
    conversions: int = 0
    revenue: float = 0.0
    unsubscribes: int = 0
    bounces: int = 0
    complaints: int = 0
    
    @property
    def open_rate(self) -> float:
        return self.opens / self.sends if self.sends > 0 else 0.0
    
    @property
    def click_rate(self) -> float:
        return self.clicks / self.sends if self.sends > 0 else 0.0
    
    @property
    def click_to_open_rate(self) -> float:
        return self.clicks / self.opens if self.opens > 0 else 0.0
    
    @property
    def conversion_rate(self) -> float:
        return self.conversions / self.sends if self.sends > 0 else 0.0
    
    @property
    def revenue_per_email(self) -> float:
        return self.revenue / self.sends if self.sends > 0 else 0.0
    
    @property
    def unsubscribe_rate(self) -> float:
        return self.unsubscribes / self.sends if self.sends > 0 else 0.0

@dataclass
class ABTest:
    """Complete A/B test configuration and results"""
    test_id: str
    name: str
    campaign_id: str
    test_element: TestElement
    primary_metric: TestMetric
    secondary_metrics: List[TestMetric] = field(default_factory=list)
    
    variants: List[Variant] = field(default_factory=list)
    
    # Test configuration
    test_percentage: float = 0.20  # 20% of list for testing
    min_sample_per_variant: int = 500
    confidence_level: float = 0.95
    test_duration_hours: int = 4
    auto_send_winner: bool = True
    
    # Status
    status: TestStatus = TestStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    winner_variant_id: Optional[str] = None
    
    def add_variant(self, name: str, content: Dict[str, Any]) -> Variant:
        variant_id = f"{self.test_id}_var_{len(self.variants)}"
        variant = Variant(variant_id=variant_id, name=name, content=content)
        self.variants.append(variant)
        return variant


class StatisticalAnalyzer:
    """
    Statistical analysis for A/B test results
    Uses Z-test for proportions
    """
    
    @staticmethod
    def calculate_z_score(p1: float, p2: float, n1: int, n2: int) -> float:
        """Calculate Z-score for difference between two proportions"""
        if n1 == 0 or n2 == 0:
            return 0.0
        
        # Pooled proportion
        p_pool = (p1 * n1 + p2 * n2) / (n1 + n2)
        
        if p_pool == 0 or p_pool == 1:
            return 0.0
        
        # Standard error
        se = math.sqrt(p_pool * (1 - p_pool) * (1/n1 + 1/n2))
        
        if se == 0:
            return 0.0
        
        return (p1 - p2) / se
    
    @staticmethod
    def z_to_p_value(z: float) -> float:
        """Convert Z-score to p-value (two-tailed)"""
        # Approximation of cumulative normal distribution
        def phi(x):
            a1, a2, a3, a4, a5 = 0.254829592, -0.284496736, 1.421413741, -1.453152027, 1.061405429
            p = 0.3275911
            sign = 1 if x >= 0 else -1
            x = abs(x) / math.sqrt(2)
            t = 1.0 / (1.0 + p * x)
            y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * math.exp(-x * x)
            return 0.5 * (1.0 + sign * y)
        
        return 2 * (1 - phi(abs(z)))
    
    @staticmethod
    def calculate_confidence_interval(p: float, n: int, confidence: float = 0.95) -> Tuple[float, float]:
        """Calculate confidence interval for a proportion"""
        if n == 0:
            return (0.0, 0.0)
        
        # Z-score for confidence level
        z_scores = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}
        z = z_scores.get(confidence, 1.96)
        
        # Standard error
        se = math.sqrt(p * (1 - p) / n)
        
        lower = max(0, p - z * se)
        upper = min(1, p + z * se)
        
        return (lower, upper)
    
    @staticmethod
    def calculate_sample_size(baseline_rate: float, 
                              min_detectable_effect: float,
                              confidence: float = 0.95,
                              power: float = 0.80) -> int:
        """
        Calculate required sample size per variant
        
        Args:
            baseline_rate: Current conversion/open rate
            min_detectable_effect: Minimum relative improvement to detect (e.g., 0.10 = 10%)
            confidence: Confidence level (default 95%)
            power: Statistical power (default 80%)
        """
        # Z-scores
        z_alpha = {0.90: 1.645, 0.95: 1.96, 0.99: 2.576}[confidence]
        z_beta = {0.80: 0.84, 0.90: 1.28}[power]
        
        p1 = baseline_rate
        p2 = baseline_rate * (1 + min_detectable_effect)
        
        # Effect size
        effect = abs(p2 - p1)
        
        if effect == 0:
            return 10000  # Default large sample
        
        # Pooled standard deviation
        p_avg = (p1 + p2) / 2
        
        # Sample size formula
        n = (2 * p_avg * (1 - p_avg) * (z_alpha + z_beta) ** 2) / (effect ** 2)
        
        return int(math.ceil(n))
    
    @staticmethod
    def is_significant(p_value: float, confidence_level: float = 0.95) -> bool:
        """Check if result is statistically significant"""
        alpha = 1 - confidence_level
        return p_value < alpha
    
    @staticmethod
    def calculate_lift(control_rate: float, variant_rate: float) -> float:
        """Calculate relative lift of variant over control"""
        if control_rate == 0:
            return 0.0
        return (variant_rate - control_rate) / control_rate


class ABTestEngine:
    """
    Complete A/B testing engine for email campaigns
    """
    
    def __init__(self):
        self.analyzer = StatisticalAnalyzer()
        self.tests: Dict[str, ABTest] = {}
    
    def create_test(self,
                    name: str,
                    campaign_id: str,
                    test_element: TestElement,
                    variants: List[Dict[str, Any]],
                    primary_metric: TestMetric = TestMetric.OPEN_RATE,
                    test_percentage: float = 0.20,
                    min_sample: int = 500,
                    confidence_level: float = 0.95,
                    test_duration_hours: int = 4) -> ABTest:
        """Create a new A/B test"""
        
        test_id = f"test_{campaign_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        test = ABTest(
            test_id=test_id,
            name=name,
            campaign_id=campaign_id,
            test_element=test_element,
            primary_metric=primary_metric,
            test_percentage=test_percentage,
            min_sample_per_variant=min_sample,
            confidence_level=confidence_level,
            test_duration_hours=test_duration_hours,
        )
        
        # Add variants
        for i, variant_data in enumerate(variants):
            variant_name = variant_data.get("name", f"Variant {chr(65 + i)}")  # A, B, C...
            test.add_variant(variant_name, variant_data.get("content", {}))
        
        self.tests[test_id] = test
        return test
    
    def assign_variant(self, test_id: str, user_id: str) -> Optional[Variant]:
        """
        Deterministically assign user to a variant
        Uses consistent hashing for stable assignment
        """
        test = self.tests.get(test_id)
        if not test or not test.variants:
            return None
        
        # Create consistent hash
        hash_input = f"{test_id}:{user_id}"
        hash_value = int(hashlib.md5(hash_input.encode()).hexdigest(), 16)
        
        # Assign to variant based on hash
        variant_index = hash_value % len(test.variants)
        return test.variants[variant_index]
    
    def record_event(self, test_id: str, variant_id: str, event_type: str, value: float = 1.0):
        """Record an event for a variant"""
        test = self.tests.get(test_id)
        if not test:
            return
        
        for variant in test.variants:
            if variant.variant_id == variant_id:
                if event_type == "send":
                    variant.sends += 1
                elif event_type == "open":
                    variant.opens += 1
                elif event_type == "click":
                    variant.clicks += 1
                elif event_type == "conversion":
                    variant.conversions += 1
                elif event_type == "revenue":
                    variant.revenue += value
                elif event_type == "unsubscribe":
                    variant.unsubscribes += 1
                elif event_type == "bounce":
                    variant.bounces += 1
                elif event_type == "complaint":
                    variant.complaints += 1
                break
    
    def analyze_test(self, test_id: str) -> Dict:
        """
        Analyze test results and determine winner
        """
        test = self.tests.get(test_id)
        if not test or len(test.variants) < 2:
            return {"error": "Invalid test or insufficient variants"}
        
        results = {
            "test_id": test_id,
            "test_name": test.name,
            "status": test.status.value,
            "variants": [],
            "winner": None,
            "is_significant": False,
            "recommendation": "",
        }
        
        # Get metric values for each variant
        control = test.variants[0]
        
        for variant in test.variants:
            # Get metric value based on primary metric
            metric_value = self._get_metric_value(variant, test.primary_metric)
            
            # Calculate confidence interval
            ci_lower, ci_upper = self.analyzer.calculate_confidence_interval(
                metric_value, variant.sends, test.confidence_level
            )
            
            variant_result = {
                "variant_id": variant.variant_id,
                "name": variant.name,
                "sends": variant.sends,
                "metric_value": metric_value,
                "confidence_interval": {"lower": ci_lower, "upper": ci_upper},
                "open_rate": variant.open_rate,
                "click_rate": variant.click_rate,
                "conversion_rate": variant.conversion_rate,
            }
            
            # Compare to control
            if variant != control:
                control_metric = self._get_metric_value(control, test.primary_metric)
                
                z_score = self.analyzer.calculate_z_score(
                    metric_value, control_metric,
                    variant.sends, control.sends
                )
                p_value = self.analyzer.z_to_p_value(z_score)
                lift = self.analyzer.calculate_lift(control_metric, metric_value)
                
                variant_result.update({
                    "vs_control": {
                        "lift": lift,
                        "lift_percentage": f"{lift * 100:.1f}%",
                        "z_score": z_score,
                        "p_value": p_value,
                        "is_significant": self.analyzer.is_significant(p_value, test.confidence_level),
                    }
                })
            
            results["variants"].append(variant_result)
        
        # Determine winner
        winner_result = self._determine_winner(test, results["variants"])
        results.update(winner_result)
        
        return results
    
    def _get_metric_value(self, variant: Variant, metric: TestMetric) -> float:
        """Get the value of a specific metric for a variant"""
        metric_map = {
            TestMetric.OPEN_RATE: variant.open_rate,
            TestMetric.CLICK_RATE: variant.click_rate,
            TestMetric.CONVERSION_RATE: variant.conversion_rate,
            TestMetric.REVENUE_PER_EMAIL: variant.revenue_per_email,
            TestMetric.UNSUBSCRIBE_RATE: variant.unsubscribe_rate,
        }
        return metric_map.get(metric, 0.0)
    
    def _determine_winner(self, test: ABTest, variant_results: List[Dict]) -> Dict:
        """Determine the winning variant"""
        if len(variant_results) < 2:
            return {"winner": None, "recommendation": "Insufficient data"}
        
        control = variant_results[0]
        best_variant = control
        best_lift = 0
        is_significant = False
        
        for variant in variant_results[1:]:
            if "vs_control" in variant:
                if variant["vs_control"]["is_significant"]:
                    if variant["vs_control"]["lift"] > best_lift:
                        best_variant = variant
                        best_lift = variant["vs_control"]["lift"]
                        is_significant = True
        
        # Check minimum sample size
        min_samples_met = all(
            v["sends"] >= test.min_sample_per_variant 
            for v in variant_results
        )
        
        if not min_samples_met:
            return {
                "winner": None,
                "is_significant": False,
                "recommendation": f"Continue testing. Minimum {test.min_sample_per_variant} sends per variant required.",
            }
        
        if is_significant:
            return {
                "winner": best_variant["variant_id"],
                "winner_name": best_variant["name"],
                "is_significant": True,
                "winning_lift": f"+{best_lift * 100:.1f}%",
                "recommendation": f"Send '{best_variant['name']}' to remaining audience.",
            }
        else:
            return {
                "winner": control["variant_id"],
                "winner_name": control["name"],
                "is_significant": False,
                "recommendation": "No significant difference. Using control as default.",
            }
    
    def get_recommended_sample_size(self,
                                     baseline_rate: float,
                                     desired_lift: float = 0.10,
                                     confidence: float = 0.95) -> Dict:
        """Get recommended sample size for a test"""
        sample_per_variant = self.analyzer.calculate_sample_size(
            baseline_rate, desired_lift, confidence
        )
        
        return {
            "sample_per_variant": sample_per_variant,
            "total_sample_2_variants": sample_per_variant * 2,
            "total_sample_3_variants": sample_per_variant * 3,
            "parameters": {
                "baseline_rate": baseline_rate,
                "minimum_detectable_lift": f"{desired_lift * 100}%",
                "confidence_level": f"{confidence * 100}%",
            }
        }


# ==========================================
# A/B TEST TEMPLATES & BEST PRACTICES
# ==========================================

AB_TEST_TEMPLATES = {
    "subject_line": {
        "name": "Subject Line Test",
        "element": TestElement.SUBJECT_LINE,
        "primary_metric": TestMetric.OPEN_RATE,
        "min_duration_hours": 2,
        "recommendations": [
            "Test one variable at a time (length, personalization, emoji, urgency)",
            "Keep variants meaningfully different",
            "Consider time zones for send time",
        ],
        "example_variants": [
            {"name": "Control", "content": {"subject": "Your weekly update is here"}},
            {"name": "Personalized", "content": {"subject": "{{first_name}}, your weekly update"}},
            {"name": "Urgency", "content": {"subject": "Don't miss your weekly update"}},
        ]
    },
    
    "send_time": {
        "name": "Send Time Test",
        "element": TestElement.SEND_TIME,
        "primary_metric": TestMetric.OPEN_RATE,
        "min_duration_hours": 24,
        "recommendations": [
            "Test at least 4 hours apart",
            "Account for subscriber time zones",
            "Run for multiple days for reliability",
        ],
        "example_variants": [
            {"name": "Morning", "content": {"send_hour": 9}},
            {"name": "Afternoon", "content": {"send_hour": 14}},
            {"name": "Evening", "content": {"send_hour": 19}},
        ]
    },
    
    "cta_button": {
        "name": "CTA Button Test",
        "element": TestElement.CTA_TEXT,
        "primary_metric": TestMetric.CLICK_RATE,
        "min_duration_hours": 4,
        "recommendations": [
            "Test action-oriented vs. benefit-oriented text",
            "Keep button placement consistent",
            "Test color separately from text",
        ],
        "example_variants": [
            {"name": "Action", "content": {"cta_text": "Shop Now"}},
            {"name": "Benefit", "content": {"cta_text": "Get 20% Off"}},
            {"name": "Urgency", "content": {"cta_text": "Claim Your Discount"}},
        ]
    },
    
    "from_name": {
        "name": "From Name Test",
        "element": TestElement.FROM_NAME,
        "primary_metric": TestMetric.OPEN_RATE,
        "min_duration_hours": 4,
        "recommendations": [
            "Test company name vs. personal name",
            "Consider brand recognition",
            "Be consistent once you find a winner",
        ],
        "example_variants": [
            {"name": "Company", "content": {"from_name": "Acme Inc"}},
            {"name": "Personal", "content": {"from_name": "Sarah from Acme"}},
            {"name": "Role", "content": {"from_name": "Acme Support Team"}},
        ]
    },
}

def create_test_from_template(template_name: str, campaign_id: str) -> Optional[ABTest]:
    """Create an A/B test from a predefined template"""
    template = AB_TEST_TEMPLATES.get(template_name)
    if not template:
        return None
    
    engine = ABTestEngine()
    test = engine.create_test(
        name=template["name"],
        campaign_id=campaign_id,
        test_element=template["element"],
        variants=template["example_variants"],
        primary_metric=template["primary_metric"],
        test_duration_hours=template["min_duration_hours"],
    )
    
    return test
