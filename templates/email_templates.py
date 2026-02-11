"""
Email Campaign Templates - 5 Core Use Cases
Welcome, Nurture, Promotion, Re-engagement, Abandoned Cart
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
import json

class CampaignType(Enum):
    WELCOME = "welcome"
    NURTURE = "nurture"
    PROMOTION = "promotion"
    RE_ENGAGEMENT = "re_engagement"
    ABANDONED_CART = "abandoned_cart"

@dataclass
class EmailTemplate:
    """Base email template structure"""
    template_id: str
    campaign_type: CampaignType
    subject_lines: List[str]  # Multiple for A/B testing
    preview_text: str
    html_body: str
    plain_text: str
    personalization_tokens: List[str]
    cta_text: str
    cta_url: str
    send_delay_hours: int = 0
    
    def to_mailchimp_format(self) -> Dict:
        return {
            "name": self.template_id,
            "html": self.html_body,
            "text": self.plain_text
        }

# ==========================================
# 1. WELCOME SERIES (3 emails over 7 days)
# ==========================================

WELCOME_TEMPLATES = [
    EmailTemplate(
        template_id="welcome_01_instant",
        campaign_type=CampaignType.WELCOME,
        subject_lines=[
            "Welcome to {{company_name}}, {{first_name}}!",
            "{{first_name}}, you're in! Here's what's next",
            "Your journey with {{company_name}} starts now"
        ],
        preview_text="Thanks for joining. Here's everything you need to get started.",
        personalization_tokens=["first_name", "company_name", "signup_date"],
        cta_text="Explore Your Dashboard",
        cta_url="{{dashboard_url}}",
        send_delay_hours=0,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Welcome to {{company_name}}</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px 20px; text-align: center; }
        .header h1 { color: #fff; margin: 0; font-size: 28px; }
        .content { padding: 40px 30px; }
        .cta-button { display: inline-block; background: #667eea; color: #fff; padding: 14px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; margin: 20px 0; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
        .unsubscribe { color: #999; text-decoration: underline; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Welcome, {{first_name}}! 🎉</h1>
        </div>
        <div class="content">
            <p>Thanks for joining {{company_name}}. We're thrilled to have you!</p>
            
            <p>Here's what you can do right now:</p>
            <ul>
                <li><strong>Complete your profile</strong> - Help us personalize your experience</li>
                <li><strong>Explore features</strong> - Discover tools that'll save you time</li>
                <li><strong>Connect with us</strong> - Follow for tips and updates</li>
            </ul>
            
            <p style="text-align: center;">
                <a href="{{dashboard_url}}" class="cta-button">Explore Your Dashboard</a>
            </p>
            
            <p>Have questions? Just reply to this email - we're here to help.</p>
            
            <p>Best,<br>The {{company_name}} Team</p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}" class="unsubscribe">Unsubscribe</a> | <a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
Welcome, {{first_name}}!

Thanks for joining {{company_name}}. We're thrilled to have you!

Here's what you can do right now:
- Complete your profile
- Explore features
- Connect with us

Get started: {{dashboard_url}}

Questions? Just reply to this email.

Best,
The {{company_name}} Team

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
    
    EmailTemplate(
        template_id="welcome_02_value",
        campaign_type=CampaignType.WELCOME,
        subject_lines=[
            "{{first_name}}, 3 quick wins to get you started",
            "Get more from {{company_name}} in 5 minutes",
            "Your first steps to success"
        ],
        preview_text="Quick tips to help you succeed with {{company_name}}.",
        personalization_tokens=["first_name", "company_name"],
        cta_text="Try These Features",
        cta_url="{{features_url}}",
        send_delay_hours=48,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 30px; border-bottom: 3px solid #667eea; }
        .content { padding: 30px; }
        .tip-card { background: #f8f9ff; border-left: 4px solid #667eea; padding: 15px 20px; margin: 15px 0; border-radius: 0 8px 8px 0; }
        .tip-number { color: #667eea; font-weight: bold; font-size: 14px; }
        .cta-button { display: inline-block; background: #667eea; color: #fff; padding: 14px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="content">
            <h2>Hey {{first_name}},</h2>
            <p>Here are 3 quick wins to help you get the most out of {{company_name}}:</p>
            
            <div class="tip-card">
                <span class="tip-number">TIP #1</span>
                <h3 style="margin: 5px 0;">Complete Your Profile</h3>
                <p style="margin: 0;">Users with complete profiles see 40% better results.</p>
            </div>
            
            <div class="tip-card">
                <span class="tip-number">TIP #2</span>
                <h3 style="margin: 5px 0;">Import Your Data</h3>
                <p style="margin: 0;">Get started faster by importing existing data.</p>
            </div>
            
            <div class="tip-card">
                <span class="tip-number">TIP #3</span>
                <h3 style="margin: 5px 0;">Set Up Automations</h3>
                <p style="margin: 0;">Save hours each week with automated workflows.</p>
            </div>
            
            <p style="text-align: center; margin-top: 30px;">
                <a href="{{features_url}}" class="cta-button">Try These Features</a>
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a> | <a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
Hey {{first_name}},

Here are 3 quick wins to help you get the most out of {{company_name}}:

TIP #1: Complete Your Profile
Users with complete profiles see 40% better results.

TIP #2: Import Your Data
Get started faster by importing existing data.

TIP #3: Set Up Automations
Save hours each week with automated workflows.

Try these features: {{features_url}}

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
    
    EmailTemplate(
        template_id="welcome_03_social_proof",
        campaign_type=CampaignType.WELCOME,
        subject_lines=[
            "{{first_name}}, see what others are achieving",
            "Join thousands of successful users",
            "Success stories from the {{company_name}} community"
        ],
        preview_text="Real results from users just like you.",
        personalization_tokens=["first_name", "company_name", "industry"],
        cta_text="Start Your Success Story",
        cta_url="{{success_url}}",
        send_delay_hours=168,  # 7 days
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 30px; }
        .content { padding: 0 30px 30px; }
        .testimonial { background: #f8f9ff; padding: 25px; border-radius: 12px; margin: 20px 0; }
        .testimonial-text { font-style: italic; font-size: 16px; margin-bottom: 15px; }
        .testimonial-author { display: flex; align-items: center; }
        .author-avatar { width: 48px; height: 48px; border-radius: 50%; margin-right: 12px; background: #667eea; }
        .stat-box { display: inline-block; text-align: center; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #fff; border-radius: 12px; margin: 10px; width: 140px; }
        .stat-number { font-size: 32px; font-weight: bold; }
        .cta-button { display: inline-block; background: #667eea; color: #fff; padding: 14px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="content">
            <h2>{{first_name}}, join thousands of successful users</h2>
            
            <div style="text-align: center; margin: 30px 0;">
                <div class="stat-box">
                    <div class="stat-number">50K+</div>
                    <div>Happy Users</div>
                </div>
                <div class="stat-box">
                    <div class="stat-number">98%</div>
                    <div>Satisfaction</div>
                </div>
            </div>
            
            <div class="testimonial">
                <div class="testimonial-text">"{{company_name}} transformed how we work. We saved 20+ hours per week and doubled our output in just 3 months."</div>
                <div class="testimonial-author">
                    <div class="author-avatar"></div>
                    <div>
                        <strong>Sarah Chen</strong><br>
                        <span style="color: #666;">Marketing Director, TechCorp</span>
                    </div>
                </div>
            </div>
            
            <p style="text-align: center; margin-top: 30px;">
                <a href="{{success_url}}" class="cta-button">Start Your Success Story</a>
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a> | <a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
{{first_name}}, join thousands of successful users

50K+ Happy Users | 98% Satisfaction Rate

---

"{{company_name}} transformed how we work. We saved 20+ hours per week and doubled our output in just 3 months."

- Sarah Chen, Marketing Director, TechCorp

---

Start your success story: {{success_url}}

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
]

# ==========================================
# 2. NURTURE SERIES (Educational content)
# ==========================================

NURTURE_TEMPLATES = [
    EmailTemplate(
        template_id="nurture_educational",
        campaign_type=CampaignType.NURTURE,
        subject_lines=[
            "{{first_name}}, {{topic_title}} [Free Guide]",
            "Learn {{topic_title}} in 10 minutes",
            "Your guide to {{topic_title}}"
        ],
        preview_text="Actionable insights to help you succeed with {{topic_title}}.",
        personalization_tokens=["first_name", "topic_title", "topic_content", "resource_url"],
        cta_text="Download Free Guide",
        cta_url="{{resource_url}}",
        send_delay_hours=0,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 30px; background: #fff; }
        .hero { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); padding: 40px 30px; color: #fff; }
        .hero h1 { margin: 0 0 15px; font-size: 26px; }
        .content { padding: 30px; }
        .key-takeaway { background: #f0fff4; border-left: 4px solid #38ef7d; padding: 15px 20px; margin: 20px 0; }
        .cta-button { display: inline-block; background: #11998e; color: #fff; padding: 14px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="hero">
            <h1>📚 {{topic_title}}</h1>
            <p style="margin: 0; opacity: 0.9;">Your comprehensive guide to mastering this topic</p>
        </div>
        <div class="content">
            <p>Hi {{first_name}},</p>
            
            <p>{{topic_intro}}</p>
            
            <div class="key-takeaway">
                <strong>Key Takeaway:</strong>
                <p style="margin: 10px 0 0;">{{key_insight}}</p>
            </div>
            
            <h3>What You'll Learn:</h3>
            <ul>
                <li>{{learning_point_1}}</li>
                <li>{{learning_point_2}}</li>
                <li>{{learning_point_3}}</li>
            </ul>
            
            <p style="text-align: center; margin-top: 30px;">
                <a href="{{resource_url}}" class="cta-button">Download Free Guide</a>
            </p>
            
            <p>Happy learning!<br>The {{company_name}} Team</p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a> | <a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
📚 {{topic_title}}

Hi {{first_name}},

{{topic_intro}}

KEY TAKEAWAY: {{key_insight}}

What You'll Learn:
- {{learning_point_1}}
- {{learning_point_2}}
- {{learning_point_3}}

Download Free Guide: {{resource_url}}

Happy learning!
The {{company_name}} Team

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
]

# ==========================================
# 3. PROMOTION TEMPLATES (Sales/Offers)
# ==========================================

PROMOTION_TEMPLATES = [
    EmailTemplate(
        template_id="promo_limited_offer",
        campaign_type=CampaignType.PROMOTION,
        subject_lines=[
            "{{first_name}}, {{discount_percent}}% off ends {{end_date}}",
            "Your exclusive {{discount_percent}}% discount inside",
            "Don't miss: {{discount_percent}}% off everything"
        ],
        preview_text="Save {{discount_percent}}% on {{product_category}} - limited time only.",
        personalization_tokens=["first_name", "discount_percent", "end_date", "product_category", "discount_code"],
        cta_text="Shop Now & Save",
        cta_url="{{shop_url}}?code={{discount_code}}",
        send_delay_hours=0,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 20px 30px; }
        .hero { background: linear-gradient(135deg, #ff6b6b 0%, #feca57 100%); padding: 50px 30px; text-align: center; color: #fff; }
        .discount-badge { font-size: 72px; font-weight: bold; text-shadow: 2px 2px 4px rgba(0,0,0,0.2); }
        .content { padding: 30px; text-align: center; }
        .code-box { background: #fff3cd; border: 2px dashed #ffc107; padding: 15px 25px; display: inline-block; font-size: 24px; font-weight: bold; letter-spacing: 3px; margin: 20px 0; }
        .countdown { font-size: 14px; color: #dc3545; margin: 15px 0; }
        .cta-button { display: inline-block; background: #ff6b6b; color: #fff; padding: 16px 40px; text-decoration: none; border-radius: 6px; font-weight: 600; font-size: 18px; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="hero">
            <p style="margin: 0; font-size: 18px;">EXCLUSIVE OFFER</p>
            <div class="discount-badge">{{discount_percent}}% OFF</div>
            <p style="margin: 0;">On all {{product_category}}</p>
        </div>
        <div class="content">
            <p>Hi {{first_name}},</p>
            <p>For a limited time, enjoy {{discount_percent}}% off your entire purchase.</p>
            
            <p><strong>Use code at checkout:</strong></p>
            <div class="code-box">{{discount_code}}</div>
            
            <p class="countdown">⏰ Offer ends {{end_date}}</p>
            
            <p>
                <a href="{{shop_url}}?code={{discount_code}}" class="cta-button">Shop Now & Save</a>
            </p>
            
            <p style="font-size: 14px; color: #666; margin-top: 30px;">
                *Discount applies to regular-priced items. Cannot be combined with other offers.
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a> | <a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
EXCLUSIVE OFFER: {{discount_percent}}% OFF

Hi {{first_name}},

For a limited time, enjoy {{discount_percent}}% off your entire purchase on all {{product_category}}.

USE CODE: {{discount_code}}

Shop now: {{shop_url}}?code={{discount_code}}

⏰ Offer ends {{end_date}}

*Discount applies to regular-priced items.

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
]

# ==========================================
# 4. RE-ENGAGEMENT TEMPLATES (Win-back)
# ==========================================

RE_ENGAGEMENT_TEMPLATES = [
    EmailTemplate(
        template_id="reengagement_we_miss_you",
        campaign_type=CampaignType.RE_ENGAGEMENT,
        subject_lines=[
            "{{first_name}}, we miss you",
            "It's been a while, {{first_name}}",
            "Come back? Here's {{discount_percent}}% off"
        ],
        preview_text="We've made improvements you'll love. Plus, a special offer just for you.",
        personalization_tokens=["first_name", "last_active_date", "discount_percent", "discount_code"],
        cta_text="Come Back & Save",
        cta_url="{{reactivate_url}}?code={{discount_code}}",
        send_delay_hours=0,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 30px; text-align: center; }
        .hero { padding: 40px 30px; text-align: center; }
        .hero-emoji { font-size: 64px; }
        .content { padding: 0 30px 30px; }
        .whats-new { background: #e8f4fd; padding: 20px; border-radius: 12px; margin: 20px 0; }
        .offer-box { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #fff; padding: 25px; border-radius: 12px; text-align: center; margin: 25px 0; }
        .offer-discount { font-size: 48px; font-weight: bold; }
        .cta-button { display: inline-block; background: #fff; color: #667eea; padding: 14px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; }
        .secondary-link { display: block; margin-top: 20px; color: #667eea; text-decoration: underline; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="hero">
            <div class="hero-emoji">👋</div>
            <h1>We miss you, {{first_name}}!</h1>
            <p style="color: #666;">It's been a while since we last saw you.</p>
        </div>
        <div class="content">
            <div class="whats-new">
                <h3 style="margin-top: 0;">✨ What's new since you've been away:</h3>
                <ul style="margin-bottom: 0;">
                    <li>New features that save you time</li>
                    <li>Improved performance & reliability</li>
                    <li>Fresh designs you'll love</li>
                </ul>
            </div>
            
            <div class="offer-box">
                <p style="margin: 0 0 10px;">Welcome back offer:</p>
                <div class="offer-discount">{{discount_percent}}% OFF</div>
                <p style="margin: 10px 0 20px;">Use code: <strong>{{discount_code}}</strong></p>
                <a href="{{reactivate_url}}?code={{discount_code}}" class="cta-button">Come Back & Save</a>
            </div>
            
            <p style="text-align: center;">
                <a href="{{unsubscribe_url}}" class="secondary-link">
                    No longer interested? Unsubscribe here
                </a>
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
👋 We miss you, {{first_name}}!

It's been a while since we last saw you.

WHAT'S NEW:
- New features that save you time
- Improved performance & reliability
- Fresh designs you'll love

WELCOME BACK OFFER: {{discount_percent}}% OFF
Use code: {{discount_code}}

Come back and save: {{reactivate_url}}?code={{discount_code}}

---
No longer interested? Unsubscribe: {{unsubscribe_url}}

{{physical_address}}
"""
    ),
]

# ==========================================
# 5. ABANDONED CART TEMPLATES (3-email series)
# ==========================================

ABANDONED_CART_TEMPLATES = [
    EmailTemplate(
        template_id="cart_reminder_1hr",
        campaign_type=CampaignType.ABANDONED_CART,
        subject_lines=[
            "{{first_name}}, you left something behind",
            "Your cart is waiting for you",
            "Did you forget something?"
        ],
        preview_text="Your items are still in your cart. Complete your purchase before they sell out.",
        personalization_tokens=["first_name", "cart_items", "cart_total", "cart_url"],
        cta_text="Complete My Order",
        cta_url="{{cart_url}}",
        send_delay_hours=1,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 20px 30px; border-bottom: 1px solid #eee; }
        .content { padding: 30px; }
        .cart-item { display: flex; padding: 15px 0; border-bottom: 1px solid #eee; }
        .item-image { width: 80px; height: 80px; background: #f4f4f4; border-radius: 8px; margin-right: 15px; }
        .item-details { flex: 1; }
        .item-price { font-weight: bold; color: #333; }
        .cart-total { background: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 8px; text-align: right; }
        .total-amount { font-size: 24px; font-weight: bold; color: #333; }
        .cta-button { display: block; background: #333; color: #fff; padding: 16px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; text-align: center; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="content">
            <h2>Hi {{first_name}}, you left items in your cart</h2>
            <p>Don't worry - we saved them for you. Complete your order before they sell out!</p>
            
            <!-- Cart items will be dynamically inserted -->
            {{cart_items_html}}
            
            <div class="cart-total">
                <span>Subtotal:</span>
                <span class="total-amount">{{cart_total}}</span>
            </div>
            
            <a href="{{cart_url}}" class="cta-button">Complete My Order</a>
            
            <p style="text-align: center; margin-top: 20px; color: #666;">
                Have questions? Reply to this email and we'll help.
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a> | <a href="{{preferences_url}}">Manage Preferences</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
Hi {{first_name}}, you left items in your cart

Don't worry - we saved them for you.

YOUR CART:
{{cart_items_text}}

Subtotal: {{cart_total}}

Complete your order: {{cart_url}}

Questions? Reply to this email.

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
    
    EmailTemplate(
        template_id="cart_reminder_24hr",
        campaign_type=CampaignType.ABANDONED_CART,
        subject_lines=[
            "{{first_name}}, your cart expires soon",
            "Last chance: Complete your order",
            "Still thinking about it?"
        ],
        preview_text="Your cart items are selling fast. Here's 10% off to complete your purchase.",
        personalization_tokens=["first_name", "cart_items", "cart_total", "cart_url", "discount_code"],
        cta_text="Get 10% Off Now",
        cta_url="{{cart_url}}?code=SAVE10",
        send_delay_hours=24,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 20px 30px; }
        .urgency-banner { background: #dc3545; color: #fff; text-align: center; padding: 12px; font-weight: 600; }
        .content { padding: 30px; }
        .discount-box { background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: #fff; padding: 25px; border-radius: 12px; text-align: center; margin: 20px 0; }
        .discount-amount { font-size: 36px; font-weight: bold; }
        .code-display { background: rgba(255,255,255,0.2); padding: 10px 20px; display: inline-block; border-radius: 6px; font-size: 20px; letter-spacing: 2px; margin-top: 10px; }
        .cta-button { display: block; background: #28a745; color: #fff; padding: 16px 32px; text-decoration: none; border-radius: 6px; font-weight: 600; text-align: center; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="urgency-banner">
            ⏰ Your cart expires in 24 hours
        </div>
        <div class="content">
            <h2>Still thinking about it, {{first_name}}?</h2>
            <p>We get it - decisions take time. Here's something to help you decide:</p>
            
            <div class="discount-box">
                <p style="margin: 0;">Special offer for you:</p>
                <div class="discount-amount">10% OFF</div>
                <div class="code-display">SAVE10</div>
            </div>
            
            {{cart_items_html}}
            
            <a href="{{cart_url}}?code=SAVE10" class="cta-button">Get 10% Off Now</a>
            
            <p style="text-align: center; margin-top: 20px; font-size: 14px; color: #666;">
                This offer expires in 24 hours.
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
⏰ Your cart expires in 24 hours

Still thinking about it, {{first_name}}?

SPECIAL OFFER: 10% OFF
Use code: SAVE10

YOUR CART:
{{cart_items_text}}

Get 10% off now: {{cart_url}}?code=SAVE10

This offer expires in 24 hours.

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
    
    EmailTemplate(
        template_id="cart_final_reminder",
        campaign_type=CampaignType.ABANDONED_CART,
        subject_lines=[
            "Final notice: Your cart is expiring",
            "{{first_name}}, last chance - 15% off",
            "⚠️ We're clearing your cart"
        ],
        preview_text="Your items will be released in 2 hours. Final offer: 15% off.",
        personalization_tokens=["first_name", "cart_items", "cart_total", "cart_url"],
        cta_text="Save My Cart (15% Off)",
        cta_url="{{cart_url}}?code=LASTCHANCE15",
        send_delay_hours=72,
        html_body="""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; color: #333; margin: 0; padding: 0; background: #f4f4f4; }
        .container { max-width: 600px; margin: 0 auto; background: #fff; }
        .header { padding: 20px 30px; }
        .alert-banner { background: #dc3545; color: #fff; text-align: center; padding: 15px; }
        .content { padding: 30px; text-align: center; }
        .final-offer { background: #333; color: #fff; padding: 30px; border-radius: 12px; margin: 25px 0; }
        .offer-amount { font-size: 48px; font-weight: bold; color: #ffc107; }
        .countdown { font-size: 14px; opacity: 0.8; }
        .cta-button { display: inline-block; background: #ffc107; color: #333; padding: 16px 40px; text-decoration: none; border-radius: 6px; font-weight: 700; font-size: 18px; }
        .footer { background: #f8f9fa; padding: 20px 30px; text-align: center; font-size: 12px; color: #666; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <img src="{{logo_url}}" alt="{{company_name}}" style="max-height: 40px;">
        </div>
        <div class="alert-banner">
            ⚠️ FINAL NOTICE: Your cart expires in 2 hours
        </div>
        <div class="content">
            <h2>Last chance, {{first_name}}</h2>
            <p>Your saved items will be released back to inventory soon.</p>
            
            <div class="final-offer">
                <p style="margin: 0 0 10px;">Our best and final offer:</p>
                <div class="offer-amount">15% OFF</div>
                <p style="margin: 10px 0;">Code: <strong style="background: rgba(255,255,255,0.2); padding: 5px 10px;">LASTCHANCE15</strong></p>
                <p class="countdown">Expires in 2 hours</p>
            </div>
            
            <a href="{{cart_url}}?code=LASTCHANCE15" class="cta-button">Save My Cart (15% Off)</a>
            
            <p style="margin-top: 30px; color: #666; font-size: 14px;">
                After this, your cart will be cleared and items may sell out.
            </p>
        </div>
        <div class="footer">
            <p>{{physical_address}}</p>
            <p><a href="{{unsubscribe_url}}">Unsubscribe</a></p>
        </div>
    </div>
</body>
</html>
""",
        plain_text="""
⚠️ FINAL NOTICE: Your cart expires in 2 hours

Last chance, {{first_name}}!

Your saved items will be released back to inventory soon.

OUR BEST OFFER: 15% OFF
Code: LASTCHANCE15

Save your cart now: {{cart_url}}?code=LASTCHANCE15

After this, your cart will be cleared and items may sell out.

---
{{physical_address}}
Unsubscribe: {{unsubscribe_url}}
"""
    ),
]

# Template registry for easy access
ALL_TEMPLATES = {
    CampaignType.WELCOME: WELCOME_TEMPLATES,
    CampaignType.NURTURE: NURTURE_TEMPLATES,
    CampaignType.PROMOTION: PROMOTION_TEMPLATES,
    CampaignType.RE_ENGAGEMENT: RE_ENGAGEMENT_TEMPLATES,
    CampaignType.ABANDONED_CART: ABANDONED_CART_TEMPLATES,
}

def get_templates_by_type(campaign_type: CampaignType) -> List[EmailTemplate]:
    return ALL_TEMPLATES.get(campaign_type, [])

def get_template_by_id(template_id: str) -> Optional[EmailTemplate]:
    for templates in ALL_TEMPLATES.values():
        for template in templates:
            if template.template_id == template_id:
                return template
    return None
