"""
Email Marketing System - Complete Usage Examples
Demonstrates all major features of the automation system
"""
import asyncio
from datetime import datetime, timedelta

# Import system components
import sys
sys.path.insert(0, '/home/claude/email_marketing_system')

from config.settings import config
from templates.email_templates import (
    CampaignType, get_templates_by_type, get_template_by_id
)
from utils.segmentation import (
    SegmentationEngine, get_all_segments, get_segment_by_id, SegmentPriority
)
from utils.ab_testing import ABTestEngine, TestMetric, TestElement, StatisticalAnalyzer
from utils.orchestrator import (
    EmailAutomationOrchestrator, CampaignContext, SpamChecker, ContentPersonalizer
)
from api.mailchimp_client import EmailMarketingService, MemberStatus


# ==========================================
# EXAMPLE 1: Template Usage
# ==========================================

def example_templates():
    """Demonstrate email template usage"""
    print("=" * 60)
    print("EXAMPLE 1: Email Templates")
    print("=" * 60)
    
    # Get all welcome templates
    welcome_templates = get_templates_by_type(CampaignType.WELCOME)
    print(f"\n📧 Found {len(welcome_templates)} welcome templates:")
    
    for template in welcome_templates:
        print(f"\n  Template: {template.template_id}")
        print(f"  Subject Lines: {len(template.subject_lines)} variants")
        print(f"  Send Delay: {template.send_delay_hours} hours")
        print(f"  CTA: {template.cta_text}")
    
    # Get abandoned cart templates
    cart_templates = get_templates_by_type(CampaignType.ABANDONED_CART)
    print(f"\n🛒 Found {len(cart_templates)} abandoned cart templates:")
    
    for template in cart_templates:
        print(f"\n  Template: {template.template_id}")
        print(f"  Delay: {template.send_delay_hours} hours")
        for i, subject in enumerate(template.subject_lines[:2], 1):
            print(f"  Subject {i}: {subject}")


# ==========================================
# EXAMPLE 2: Segmentation
# ==========================================

def example_segmentation():
    """Demonstrate audience segmentation"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Audience Segmentation")
    print("=" * 60)
    
    engine = SegmentationEngine()
    
    # Get all segments
    all_segments = get_all_segments()
    print(f"\n📊 Total segments defined: {len(all_segments)}")
    
    # Group by priority
    critical = [s for s in all_segments if s.priority == SegmentPriority.CRITICAL]
    high = [s for s in all_segments if s.priority == SegmentPriority.HIGH]
    
    print(f"\n🔴 CRITICAL Priority Segments ({len(critical)}):")
    for seg in critical:
        print(f"   - {seg.name}: {seg.description}")
    
    print(f"\n🟠 HIGH Priority Segments ({len(high)}):")
    for seg in high[:5]:  # Show first 5
        print(f"   - {seg.name}: {seg.description}")
    
    # Evaluate a sample user
    sample_user = {
        "cart_abandoned": True,
        "cart_abandoned_at": datetime.utcnow() - timedelta(hours=2),
        "purchase_completed": False,
        "total_spent": 750,
        "purchase_count": 4,
        "email_open_rate": 0.65,
        "email_click_rate": 0.25,
        "subscriber_days": 120,
    }
    
    matching_segments = engine.evaluate_user(sample_user)
    print(f"\n👤 Sample User Matches {len(matching_segments)} Segments:")
    for seg in matching_segments[:5]:
        print(f"   - {seg.name} ({seg.priority.name})")
    
    # Get recommended segments for campaign type
    promo_segments = engine.get_priority_segments_for_campaign("promotion")
    print(f"\n🎯 Recommended for Promotional Campaigns:")
    for seg in promo_segments:
        print(f"   - {seg.name}")


# ==========================================
# EXAMPLE 3: A/B Testing
# ==========================================

def example_ab_testing():
    """Demonstrate A/B testing framework"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: A/B Testing Framework")
    print("=" * 60)
    
    engine = ABTestEngine()
    analyzer = StatisticalAnalyzer()
    
    # Create a subject line test
    test = engine.create_test(
        name="Summer Sale Subject Lines",
        campaign_id="summer_sale_2024",
        test_element=TestElement.SUBJECT_LINE,
        variants=[
            {"name": "Control", "content": {"subject": "Summer Sale - 20% Off"}},
            {"name": "Urgency", "content": {"subject": "24 Hours Only: 20% Off Everything"}},
            {"name": "Personalized", "content": {"subject": "{{first_name}}, your exclusive 20% off"}},
        ],
        primary_metric=TestMetric.OPEN_RATE,
        confidence_level=0.95,
    )
    
    print(f"\n🧪 Created Test: {test.name}")
    print(f"   Test ID: {test.test_id}")
    print(f"   Variants: {len(test.variants)}")
    print(f"   Metric: {test.primary_metric.value}")
    
    # Simulate test results
    test.variants[0].sends = 1000
    test.variants[0].opens = 210  # 21% open rate
    test.variants[1].sends = 1000
    test.variants[1].opens = 285  # 28.5% open rate
    test.variants[2].sends = 1000
    test.variants[2].opens = 258  # 25.8% open rate
    
    # Analyze results
    results = engine.analyze_test(test.test_id)
    
    print(f"\n📈 Test Results:")
    for variant in results["variants"]:
        print(f"\n   {variant['name']}:")
        print(f"   - Sends: {variant['sends']}")
        print(f"   - Open Rate: {variant['metric_value']:.1%}")
        if "vs_control" in variant:
            print(f"   - Lift vs Control: {variant['vs_control']['lift_percentage']}")
            print(f"   - P-Value: {variant['vs_control']['p_value']:.4f}")
            print(f"   - Significant: {variant['vs_control']['is_significant']}")
    
    print(f"\n🏆 Winner: {results.get('winner_name', 'None')}")
    print(f"   Recommendation: {results.get('recommendation', 'N/A')}")
    
    # Sample size calculator
    print(f"\n📐 Sample Size Calculator:")
    recommendation = engine.get_recommended_sample_size(
        baseline_rate=0.21,  # 21% baseline open rate
        desired_lift=0.15,   # Want to detect 15% improvement
        confidence=0.95
    )
    print(f"   For 15% lift detection at 95% confidence:")
    print(f"   - Per variant: {recommendation['sample_per_variant']:,} emails")
    print(f"   - 2 variants total: {recommendation['total_sample_2_variants']:,} emails")


# ==========================================
# EXAMPLE 4: Spam Checking
# ==========================================

def example_spam_checking():
    """Demonstrate spam filter checking"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Spam Filter Checking")
    print("=" * 60)
    
    checker = SpamChecker()
    
    # Test a good subject/body
    good_subject = "Your weekly newsletter from Acme"
    good_body = """
    <p>Hi there,</p>
    <p>Here's what's new this week at Acme. We've been working on some 
    exciting features we think you'll love.</p>
    <p><a href="https://acme.com/features">Check them out</a></p>
    """
    
    print("\n✅ Testing Good Email:")
    print(f"   Subject: {good_subject}")
    result = checker.check_content(good_subject, good_body)
    print(f"   Score: {result['score']}/100")
    print(f"   Passed: {result['passed']}")
    
    # Test a spammy subject/body
    spam_subject = "ACT NOW!!! FREE MONEY - LIMITED TIME OFFER!!!"
    spam_body = """
    <p>CONGRATULATIONS!!! YOU'VE WON!!!</p>
    <p>CLICK HERE NOW to claim your FREE prize! This is NOT SPAM!</p>
    <p>URGENT: Act now before it's too late!</p>
    <a href="#">Link 1</a>
    <a href="#">Link 2</a>
    <a href="#">Link 3</a>
    <a href="#">Link 4</a>
    <a href="#">Link 5</a>
    <a href="#">Link 6</a>
    """
    
    print("\n❌ Testing Spammy Email:")
    print(f"   Subject: {spam_subject}")
    result = checker.check_content(spam_subject, spam_body)
    print(f"   Score: {result['score']}/100")
    print(f"   Passed: {result['passed']}")
    print(f"   Issues Found:")
    for issue in result['issues'][:5]:
        print(f"   - {issue}")
    print(f"   Recommendations:")
    for rec in result['recommendations'][:3]:
        print(f"   - {rec}")


# ==========================================
# EXAMPLE 5: Content Personalization
# ==========================================

def example_personalization():
    """Demonstrate content personalization"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Content Personalization")
    print("=" * 60)
    
    context = CampaignContext(
        company_name="Acme Inc",
        logo_url="https://acme.com/logo.png",
        physical_address="123 Main St, San Francisco, CA 94102",
        dashboard_url="https://app.acme.com/dashboard",
        custom_fields={
            "support_email": "support@acme.com",
            "current_year": "2024",
        }
    )
    
    personalizer = ContentPersonalizer(context)
    
    template = """
    Hello {{first_name}},
    
    Welcome to {{company_name}}! We're excited to have you.
    
    Get started at: {{dashboard_url}}
    
    Need help? Contact us at {{support_email}}
    
    © {{current_year}} {{company_name}}
    {{physical_address}}
    """
    
    # Personalize with subscriber data
    subscriber = {
        "first_name": "John",
        "last_name": "Doe",
    }
    
    result = personalizer.personalize(template, subscriber)
    
    print("\n📝 Original Template:")
    print(template[:200] + "...")
    
    print("\n✨ Personalized Result:")
    print(result)


# ==========================================
# EXAMPLE 6: Full Campaign Creation
# ==========================================

async def example_campaign_creation():
    """Demonstrate full campaign creation workflow"""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Full Campaign Creation")
    print("=" * 60)
    
    context = CampaignContext(
        company_name="Demo Company",
        logo_url="https://example.com/logo.png",
        physical_address="456 Business Ave, New York, NY 10001",
    )
    
    orchestrator = EmailAutomationOrchestrator(context=context)
    
    try:
        # Create promotional campaign with A/B testing
        campaign = await orchestrator.create_campaign(
            name="Black Friday Sale 2024",
            campaign_type=CampaignType.PROMOTION,
            enable_ab_test=True,
        )
        
        print(f"\n🚀 Campaign Created:")
        print(f"   ID: {campaign.campaign_id}")
        print(f"   Name: {campaign.name}")
        print(f"   Type: {campaign.campaign_type.value}")
        print(f"   Phase: {campaign.phase.value}")
        print(f"   Template: {campaign.template.template_id}")
        
        if campaign.ab_test:
            print(f"\n   A/B Test: {campaign.ab_test.name}")
            print(f"   Variants: {len(campaign.ab_test.variants)}")
            for v in campaign.ab_test.variants:
                print(f"     - {v.name}: {v.content.get('subject', 'N/A')[:50]}...")
        
        print(f"\n   Target Segments ({len(campaign.segments)}):")
        for seg in campaign.segments[:3]:
            print(f"     - {seg.name}")
        
        # Create welcome automation
        print("\n📬 Creating Welcome Series Automation...")
        welcome = await orchestrator.create_welcome_automation(list_id="demo_list")
        
        print(f"   Emails in series: {len(welcome['emails'])}")
        for email in welcome['emails']:
            print(f"     - Delay: {email['delay_hours']}h | {email['subject'][:40]}...")
        
        # Create abandoned cart automation
        print("\n🛒 Creating Abandoned Cart Automation...")
        cart = await orchestrator.create_abandoned_cart_automation(list_id="demo_list")
        
        print(f"   Recovery emails: {len(cart['emails'])}")
        print(f"   Recovery window: {cart['recovery_window_hours']} hours")
        
    finally:
        await orchestrator.close()


# ==========================================
# EXAMPLE 7: Compliance Check
# ==========================================

def example_compliance():
    """Demonstrate compliance configuration"""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Compliance Configuration")
    print("=" * 60)
    
    print("\n📋 Current Compliance Thresholds:")
    print(f"   Max Bounce Rate: {config.compliance.max_bounce_rate:.1%}")
    print(f"   Max Complaint Rate: {config.compliance.max_complaint_rate:.2%}")
    print(f"   Max Unsubscribe Rate: {config.compliance.max_unsubscribe_rate:.1%}")
    print(f"   Unsubscribe Process: {config.compliance.unsubscribe_process_hours} hours (immediate)")
    print(f"   Double Opt-in: {config.compliance.require_double_optin}")
    print(f"   Data Retention: {config.compliance.data_retention_days} days")
    
    print("\n📊 Industry Benchmarks:")
    for industry, benchmarks in config.performance.industry_benchmarks.items():
        print(f"\n   {industry.title()}:")
        print(f"     Open Rate: {benchmarks['open_rate']:.1%}")
        print(f"     Click Rate: {benchmarks['click_rate']:.1%}")
    
    print("\n⏰ Send Time Optimization:")
    print(f"   Default Hours: {config.send_time.default_send_hours}")
    print(f"   Default Days: {config.send_time.default_send_days} (Mon=0)")
    
    for industry, times in config.send_time.industry_times.items():
        print(f"\n   {industry.upper()}:")
        print(f"     Best Hours: {times['hours']}")
        print(f"     Best Days: {times['days']}")


# ==========================================
# RUN ALL EXAMPLES
# ==========================================

async def main():
    """Run all examples"""
    print("\n" + "🚀 EMAIL MARKETING AUTOMATION SYSTEM - EXAMPLES " + "🚀")
    print("=" * 60)
    
    example_templates()
    example_segmentation()
    example_ab_testing()
    example_spam_checking()
    example_personalization()
    await example_campaign_creation()
    example_compliance()
    
    print("\n" + "=" * 60)
    print("✅ All examples completed successfully!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
