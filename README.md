# 📧 Intelligent Email Marketing Automation System

A production-ready, AI-powered email marketing system that automates campaign creation, A/B testing, sending, and optimization while maximizing deliverability and conversions.

## 🎯 Overview

This system provides end-to-end email marketing automation with:
- **5 Campaign Templates** (Welcome, Nurture, Promotion, Re-engagement, Abandoned Cart)
- **Advanced Segmentation** (Behavioral, Engagement, Lifecycle, Demographic)
- **Statistical A/B Testing** with automatic winner selection
- **Full Mailchimp API Integration**
- **GDPR/CAN-SPAM Compliance** built-in
- **Real-time Performance Dashboard**

## 📁 Project Structure

```
email_marketing_system/
├── config/
│   └── settings.py           # Configuration, compliance thresholds, benchmarks
├── templates/
│   └── email_templates.py    # 5 campaign type templates with HTML/plaintext
├── utils/
│   ├── segmentation.py       # 25+ audience segment definitions
│   ├── ab_testing.py         # Statistical A/B testing framework
│   └── orchestrator.py       # Main automation engine
├── api/
│   └── mailchimp_client.py   # Full Mailchimp Marketing API client
└── dashboards/
    └── PerformanceDashboard.jsx  # React analytics dashboard
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install aiohttp
npm install react recharts lucide-react
```

### 2. Configure Mailchimp API

```python
# Set environment variables
export MAILCHIMP_API_KEY="your-api-key-us1"
export MAILCHIMP_SERVER="us1"
```

### 3. Create Your First Campaign

```python
import asyncio
from utils.orchestrator import EmailAutomationOrchestrator, CampaignContext
from templates.email_templates import CampaignType

async def main():
    context = CampaignContext(
        company_name="Your Company",
        logo_url="https://example.com/logo.png",
        physical_address="123 Business St, City, State 12345"
    )
    
    orchestrator = EmailAutomationOrchestrator(context=context)
    
    # Create a promotional campaign with A/B testing
    campaign = await orchestrator.create_campaign(
        name="Summer Sale 2024",
        campaign_type=CampaignType.PROMOTION,
        enable_ab_test=True
    )
    
    print(f"Campaign created: {campaign.campaign_id}")
    await orchestrator.close()

asyncio.run(main())
```

## 📋 Campaign Templates

### 1. Welcome Series (3 emails)
- **Email 1** (Instant): Welcome + onboarding CTA
- **Email 2** (48 hours): Quick wins + feature highlights
- **Email 3** (7 days): Social proof + success stories

### 2. Nurture Flow
- Educational content delivery
- Personalized topic recommendations
- Lead scoring triggers

### 3. Promotional
- Time-sensitive offers
- Dynamic discount codes
- Urgency messaging

### 4. Re-engagement
- Win-back campaigns
- "We miss you" messaging
- Special return offers

### 5. Abandoned Cart (3 emails)
- **Email 1** (1 hour): Reminder
- **Email 2** (24 hours): 10% discount offer
- **Email 3** (72 hours): Final 15% discount

## 🎯 Segmentation Strategy

### Behavioral Segments
| Segment | Criteria | Priority |
|---------|----------|----------|
| Abandoned Cart (1hr) | Cart abandoned within 1 hour | CRITICAL |
| High-Value Customers | LTV top 20% OR 5+ purchases | HIGH |
| Browse Abandoners | 3+ products viewed, no cart | MEDIUM |

### Engagement Segments
| Segment | Criteria | Priority |
|---------|----------|----------|
| Highly Engaged | 80%+ open rate, 40%+ click rate | HIGH |
| Declining Engagement | Open rate dropped 50%+ in 30 days | HIGH |
| Inactive 90+ Days | No opens/visits in 90 days | LOW |

### Lifecycle Segments
| Segment | Criteria | Priority |
|---------|----------|----------|
| New Subscribers | Subscribed < 24 hours | HIGH |
| First-Time Buyers | 1 purchase in last 7 days | HIGH |
| Churning Customers | 2+ purchases, none in 60 days | CRITICAL |

## 📊 A/B Testing Framework

### Test Configuration
```python
from utils.ab_testing import ABTestEngine, TestElement, TestMetric

engine = ABTestEngine()

test = engine.create_test(
    name="Subject Line Test",
    campaign_id="campaign_123",
    test_element=TestElement.SUBJECT_LINE,
    variants=[
        {"name": "Control", "content": {"subject": "Your weekly update"}},
        {"name": "Personalized", "content": {"subject": "{{first_name}}, your update"}},
    ],
    primary_metric=TestMetric.OPEN_RATE,
    confidence_level=0.95,
    min_sample=500
)
```

### Success Criteria
- **Minimum sample**: 500 sends per variant
- **Confidence level**: 95%
- **Test duration**: 4 hours minimum
- **Winner selection**: Automatic based on statistical significance

### Statistical Methods
- Z-test for proportion comparisons
- Confidence interval calculations
- Sample size recommendations
- Lift percentage calculations

## 🔌 Mailchimp API Integration

### Available Operations

#### Audiences
```python
# Get all audiences
audiences = await service.audiences.get_audiences()

# Add member with tags
await service.audiences.add_member(
    list_id="abc123",
    email="user@example.com",
    status=MemberStatus.SUBSCRIBED,
    merge_fields={"FNAME": "John"},
    tags=["vip", "newsletter"]
)
```

#### Campaigns
```python
# Create and send campaign
campaign = await service.create_and_send_campaign(
    list_id="abc123",
    subject="Hello World",
    html_content="<h1>Hello!</h1>",
    from_name="Your Company",
    reply_to="hello@example.com",
    send_now=True
)
```

#### Reporting
```python
# Get campaign performance
report = await service.reports.get_campaign_report(campaign_id)
print(f"Open rate: {report['opens']['open_rate']}")
```

## ✅ Compliance Features

### GDPR Compliance
- Double opt-in support
- Immediate unsubscribe processing
- Right to be forgotten (permanent deletion)
- Data retention policies (3 years default)

### CAN-SPAM Compliance
- Physical address in every email
- Clear unsubscribe links
- Honest subject lines
- Spam trigger avoidance

### Sender Reputation Thresholds
| Metric | Threshold | Action if Exceeded |
|--------|-----------|-------------------|
| Bounce Rate | < 2% | Pause sending, clean list |
| Complaint Rate | < 0.1% | Review content, check targeting |
| Unsubscribe Rate | < 0.5% | Evaluate frequency, improve content |

### Spam Filter Checks
- Blocked words detection
- Caps percentage limit (20%)
- Exclamation mark limits
- Emoji count restrictions
- Link count validation

## 📈 Performance Targets

### KPI Goals (vs Industry Average)
| Metric | Target | Industry Avg |
|--------|--------|--------------|
| Open Rate | +30% | 21.3% |
| Click Rate | +50% | 2.7% |
| Conversion Rate | Varies | 4.0% |

### Industry Benchmarks
| Industry | Open Rate | Click Rate |
|----------|-----------|------------|
| E-commerce | 15.6% | 2.2% |
| SaaS | 21.8% | 3.2% |
| B2B | 19.5% | 2.8% |
| Media | 22.3% | 4.5% |

## 🎨 Dashboard Features

The React dashboard (`PerformanceDashboard.jsx`) includes:

- **Overview Tab**: Key metrics, engagement trends, revenue attribution
- **Campaigns Tab**: Performance comparison table with benchmarks
- **Segments Tab**: Segment health and distribution charts
- **Tests Tab**: A/B test results with statistical confidence

### Key Metrics Displayed
- Open Rate with target comparison
- Click Rate with industry benchmark
- Conversion Rate tracking
- Revenue attribution by campaign
- List health & compliance status

## 🔧 Configuration Options

### Send Time Optimization
```python
# Industry-specific optimal times
{
    "b2b": {"hours": [9, 10, 11], "days": [1, 2, 3]},
    "ecommerce": {"hours": [10, 14, 20], "days": [0, 4, 5]},
    "saas": {"hours": [10, 11, 14], "days": [1, 2, 3, 4]},
}
```

### Rate Limiting
- 10 requests/second to Mailchimp API
- Max 500 batch operations
- 10 concurrent requests max

## 🛡️ Error Handling

```python
from api.mailchimp_client import MailchimpError

try:
    await service.campaigns.send_campaign(campaign_id)
except MailchimpError as e:
    print(f"Error: {e.message}")
    print(f"Status: {e.status_code}")
    print(f"Detail: {e.detail}")
```

## 📚 Best Practices

### Subject Line Testing
1. Test one variable at a time
2. Keep variants meaningfully different
3. Consider time zones
4. Run for minimum 4 hours

### Segmentation
1. Start with behavioral segments (highest ROI)
2. Layer engagement on top
3. Use lifecycle for timing
4. Demographics for personalization

### Deliverability
1. Maintain clean lists (remove bounces immediately)
2. Warm up new IPs gradually
3. Authenticate domains (SPF, DKIM, DMARC)
4. Monitor sender reputation daily

## 📄 License

MIT License - Feel free to use in commercial projects.

## 🤝 Support

For questions or customization requests, contact your development team.

---

Built with ❤️ for maximum email marketing ROI
