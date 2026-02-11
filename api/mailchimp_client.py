"""
Mailchimp API Integration
Complete integration for campaigns, audiences, automation, and analytics
"""
import asyncio
import aiohttp
import hashlib
import json
import time
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
from enum import Enum
import base64

# Import local configs
import sys
sys.path.append('/home/claude/email_marketing_system')
from config.settings import config

class MailchimpError(Exception):
    """Custom exception for Mailchimp API errors"""
    def __init__(self, message: str, status_code: int = None, detail: str = None):
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(self.message)

class CampaignStatus(Enum):
    SAVE = "save"
    PAUSED = "paused"
    SCHEDULE = "schedule"
    SENDING = "sending"
    SENT = "sent"

class MemberStatus(Enum):
    SUBSCRIBED = "subscribed"
    UNSUBSCRIBED = "unsubscribed"
    CLEANED = "cleaned"
    PENDING = "pending"
    TRANSACTIONAL = "transactional"


class RateLimiter:
    """Token bucket rate limiter for API calls"""
    
    def __init__(self, requests_per_second: int = 10):
        self.rate = requests_per_second
        self.tokens = requests_per_second
        self.last_update = time.time()
        self._lock = asyncio.Lock()
    
    async def acquire(self):
        async with self._lock:
            now = time.time()
            elapsed = now - self.last_update
            self.tokens = min(self.rate, self.tokens + elapsed * self.rate)
            self.last_update = now
            
            if self.tokens < 1:
                wait_time = (1 - self.tokens) / self.rate
                await asyncio.sleep(wait_time)
                self.tokens = 0
            else:
                self.tokens -= 1


class MailchimpClient:
    """
    Async Mailchimp Marketing API client
    Handles authentication, rate limiting, and error handling
    """
    
    def __init__(self, api_key: str = None, server_prefix: str = None):
        self.api_key = api_key or config.mailchimp.api_key
        self.server_prefix = server_prefix or config.mailchimp.server_prefix
        self.base_url = f"https://{self.server_prefix}.api.mailchimp.com/3.0"
        self.rate_limiter = RateLimiter(config.mailchimp.requests_per_second)
        self._session: Optional[aiohttp.ClientSession] = None
    
    @property
    def auth_header(self) -> Dict[str, str]:
        credentials = base64.b64encode(f"anystring:{self.api_key}".encode()).decode()
        return {
            "Authorization": f"Basic {credentials}",
            "Content-Type": "application/json",
        }
    
    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(headers=self.auth_header)
        return self._session
    
    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def _request(self, 
                       method: str, 
                       endpoint: str, 
                       data: Dict = None,
                       params: Dict = None) -> Dict:
        """Make an API request with rate limiting and error handling"""
        await self.rate_limiter.acquire()
        
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        session = await self._get_session()
        
        try:
            async with session.request(
                method=method,
                url=url,
                json=data,
                params=params,
            ) as response:
                response_data = await response.json()
                
                if response.status >= 400:
                    raise MailchimpError(
                        message=response_data.get("title", "API Error"),
                        status_code=response.status,
                        detail=response_data.get("detail", ""),
                    )
                
                return response_data
                
        except aiohttp.ClientError as e:
            raise MailchimpError(f"Network error: {str(e)}")
    
    async def get(self, endpoint: str, params: Dict = None) -> Dict:
        return await self._request("GET", endpoint, params=params)
    
    async def post(self, endpoint: str, data: Dict = None) -> Dict:
        return await self._request("POST", endpoint, data=data)
    
    async def patch(self, endpoint: str, data: Dict = None) -> Dict:
        return await self._request("PATCH", endpoint, data=data)
    
    async def put(self, endpoint: str, data: Dict = None) -> Dict:
        return await self._request("PUT", endpoint, data=data)
    
    async def delete(self, endpoint: str) -> Dict:
        return await self._request("DELETE", endpoint)


class AudienceManager:
    """
    Manage Mailchimp audiences (lists) and members
    """
    
    def __init__(self, client: MailchimpClient):
        self.client = client
    
    @staticmethod
    def get_subscriber_hash(email: str) -> str:
        """Get MD5 hash of lowercase email for subscriber ID"""
        return hashlib.md5(email.lower().encode()).hexdigest()
    
    # ==========================================
    # AUDIENCE (LIST) OPERATIONS
    # ==========================================
    
    async def get_audiences(self, count: int = 10, offset: int = 0) -> Dict:
        """Get all audiences"""
        return await self.client.get("lists", params={
            "count": count,
            "offset": offset,
        })
    
    async def get_audience(self, list_id: str) -> Dict:
        """Get audience details"""
        return await self.client.get(f"lists/{list_id}")
    
    async def create_audience(self, 
                              name: str,
                              permission_reminder: str,
                              email_type_option: bool = True,
                              contact: Dict = None,
                              campaign_defaults: Dict = None) -> Dict:
        """Create a new audience"""
        data = {
            "name": name,
            "permission_reminder": permission_reminder,
            "email_type_option": email_type_option,
            "contact": contact or {
                "company": "Your Company",
                "address1": "123 Main St",
                "city": "Anytown",
                "state": "CA",
                "zip": "12345",
                "country": "US",
            },
            "campaign_defaults": campaign_defaults or {
                "from_name": "Your Company",
                "from_email": "hello@example.com",
                "subject": "",
                "language": "en",
            },
        }
        return await self.client.post("lists", data=data)
    
    # ==========================================
    # MEMBER OPERATIONS
    # ==========================================
    
    async def get_members(self, 
                          list_id: str, 
                          count: int = 100,
                          offset: int = 0,
                          status: MemberStatus = None) -> Dict:
        """Get audience members"""
        params = {"count": count, "offset": offset}
        if status:
            params["status"] = status.value
        return await self.client.get(f"lists/{list_id}/members", params=params)
    
    async def get_member(self, list_id: str, email: str) -> Dict:
        """Get a specific member"""
        subscriber_hash = self.get_subscriber_hash(email)
        return await self.client.get(f"lists/{list_id}/members/{subscriber_hash}")
    
    async def add_member(self,
                         list_id: str,
                         email: str,
                         status: MemberStatus = MemberStatus.SUBSCRIBED,
                         merge_fields: Dict = None,
                         tags: List[str] = None,
                         interests: Dict = None) -> Dict:
        """Add a new member to audience"""
        data = {
            "email_address": email,
            "status": status.value,
        }
        if merge_fields:
            data["merge_fields"] = merge_fields
        if tags:
            data["tags"] = tags
        if interests:
            data["interests"] = interests
        
        return await self.client.post(f"lists/{list_id}/members", data=data)
    
    async def update_member(self,
                            list_id: str,
                            email: str,
                            status: MemberStatus = None,
                            merge_fields: Dict = None,
                            interests: Dict = None) -> Dict:
        """Update a member"""
        subscriber_hash = self.get_subscriber_hash(email)
        data = {}
        if status:
            data["status"] = status.value
        if merge_fields:
            data["merge_fields"] = merge_fields
        if interests:
            data["interests"] = interests
        
        return await self.client.patch(f"lists/{list_id}/members/{subscriber_hash}", data=data)
    
    async def unsubscribe_member(self, list_id: str, email: str) -> Dict:
        """Unsubscribe a member (GDPR/CAN-SPAM compliant)"""
        return await self.update_member(list_id, email, status=MemberStatus.UNSUBSCRIBED)
    
    async def delete_member(self, list_id: str, email: str) -> Dict:
        """Permanently delete a member (GDPR right to be forgotten)"""
        subscriber_hash = self.get_subscriber_hash(email)
        return await self.client.delete(f"lists/{list_id}/members/{subscriber_hash}")
    
    async def batch_subscribe(self,
                              list_id: str,
                              members: List[Dict],
                              update_existing: bool = True) -> Dict:
        """Batch subscribe multiple members"""
        data = {
            "members": [
                {
                    "email_address": m["email"],
                    "status": m.get("status", "subscribed"),
                    "merge_fields": m.get("merge_fields", {}),
                }
                for m in members
            ],
            "update_existing": update_existing,
        }
        return await self.client.post(f"lists/{list_id}", data=data)
    
    # ==========================================
    # SEGMENT OPERATIONS
    # ==========================================
    
    async def get_segments(self, list_id: str, count: int = 50) -> Dict:
        """Get all segments for an audience"""
        return await self.client.get(f"lists/{list_id}/segments", params={"count": count})
    
    async def create_segment(self,
                             list_id: str,
                             name: str,
                             conditions: List[Dict],
                             match: str = "all") -> Dict:
        """Create a segment"""
        data = {
            "name": name,
            "options": {
                "match": match,
                "conditions": conditions,
            },
        }
        return await self.client.post(f"lists/{list_id}/segments", data=data)
    
    async def get_segment_members(self, 
                                   list_id: str, 
                                   segment_id: str,
                                   count: int = 100) -> Dict:
        """Get members in a segment"""
        return await self.client.get(
            f"lists/{list_id}/segments/{segment_id}/members",
            params={"count": count}
        )
    
    # ==========================================
    # TAG OPERATIONS
    # ==========================================
    
    async def add_tags(self, list_id: str, email: str, tags: List[str]) -> Dict:
        """Add tags to a member"""
        subscriber_hash = self.get_subscriber_hash(email)
        data = {
            "tags": [{"name": tag, "status": "active"} for tag in tags]
        }
        return await self.client.post(
            f"lists/{list_id}/members/{subscriber_hash}/tags",
            data=data
        )
    
    async def remove_tags(self, list_id: str, email: str, tags: List[str]) -> Dict:
        """Remove tags from a member"""
        subscriber_hash = self.get_subscriber_hash(email)
        data = {
            "tags": [{"name": tag, "status": "inactive"} for tag in tags]
        }
        return await self.client.post(
            f"lists/{list_id}/members/{subscriber_hash}/tags",
            data=data
        )


class CampaignManager:
    """
    Manage email campaigns
    """
    
    def __init__(self, client: MailchimpClient):
        self.client = client
    
    async def get_campaigns(self,
                            count: int = 50,
                            offset: int = 0,
                            status: CampaignStatus = None,
                            since_send_time: datetime = None) -> Dict:
        """Get campaigns"""
        params = {"count": count, "offset": offset}
        if status:
            params["status"] = status.value
        if since_send_time:
            params["since_send_time"] = since_send_time.isoformat()
        return await self.client.get("campaigns", params=params)
    
    async def get_campaign(self, campaign_id: str) -> Dict:
        """Get campaign details"""
        return await self.client.get(f"campaigns/{campaign_id}")
    
    async def create_campaign(self,
                              list_id: str,
                              subject: str,
                              preview_text: str,
                              from_name: str,
                              reply_to: str,
                              template_id: str = None,
                              segment_id: str = None,
                              title: str = None) -> Dict:
        """Create a new campaign"""
        data = {
            "type": "regular",
            "recipients": {
                "list_id": list_id,
            },
            "settings": {
                "subject_line": subject,
                "preview_text": preview_text,
                "from_name": from_name,
                "reply_to": reply_to,
                "title": title or subject,
            },
        }
        
        if segment_id:
            data["recipients"]["segment_opts"] = {"saved_segment_id": int(segment_id)}
        
        if template_id:
            data["settings"]["template_id"] = int(template_id)
        
        return await self.client.post("campaigns", data=data)
    
    async def update_campaign(self, campaign_id: str, settings: Dict) -> Dict:
        """Update campaign settings"""
        return await self.client.patch(f"campaigns/{campaign_id}", data={"settings": settings})
    
    async def set_campaign_content(self,
                                   campaign_id: str,
                                   html: str = None,
                                   plain_text: str = None,
                                   template_id: int = None) -> Dict:
        """Set campaign content"""
        data = {}
        if html:
            data["html"] = html
        if plain_text:
            data["plain_text"] = plain_text
        if template_id:
            data["template"] = {"id": template_id}
        
        return await self.client.put(f"campaigns/{campaign_id}/content", data=data)
    
    async def send_campaign(self, campaign_id: str) -> Dict:
        """Send a campaign immediately"""
        return await self.client.post(f"campaigns/{campaign_id}/actions/send")
    
    async def schedule_campaign(self, campaign_id: str, send_time: datetime) -> Dict:
        """Schedule a campaign"""
        data = {"schedule_time": send_time.isoformat()}
        return await self.client.post(f"campaigns/{campaign_id}/actions/schedule", data=data)
    
    async def unschedule_campaign(self, campaign_id: str) -> Dict:
        """Unschedule a campaign"""
        return await self.client.post(f"campaigns/{campaign_id}/actions/unschedule")
    
    async def pause_campaign(self, campaign_id: str) -> Dict:
        """Pause a sending campaign"""
        return await self.client.post(f"campaigns/{campaign_id}/actions/pause")
    
    async def replicate_campaign(self, campaign_id: str) -> Dict:
        """Create a copy of a campaign"""
        return await self.client.post(f"campaigns/{campaign_id}/actions/replicate")
    
    async def delete_campaign(self, campaign_id: str) -> Dict:
        """Delete a campaign"""
        return await self.client.delete(f"campaigns/{campaign_id}")
    
    async def send_test_email(self, campaign_id: str, test_emails: List[str]) -> Dict:
        """Send a test email"""
        data = {
            "test_emails": test_emails,
            "send_type": "html",
        }
        return await self.client.post(f"campaigns/{campaign_id}/actions/test", data=data)


class ReportingManager:
    """
    Campaign reporting and analytics
    """
    
    def __init__(self, client: MailchimpClient):
        self.client = client
    
    async def get_campaign_report(self, campaign_id: str) -> Dict:
        """Get campaign performance report"""
        return await self.client.get(f"reports/{campaign_id}")
    
    async def get_campaign_open_details(self, 
                                         campaign_id: str,
                                         count: int = 100,
                                         offset: int = 0) -> Dict:
        """Get open activity details"""
        return await self.client.get(
            f"reports/{campaign_id}/open-details",
            params={"count": count, "offset": offset}
        )
    
    async def get_campaign_click_details(self, 
                                          campaign_id: str,
                                          count: int = 100) -> Dict:
        """Get click activity details"""
        return await self.client.get(
            f"reports/{campaign_id}/click-details",
            params={"count": count}
        )
    
    async def get_campaign_unsubscribes(self, campaign_id: str, count: int = 100) -> Dict:
        """Get unsubscribed members from campaign"""
        return await self.client.get(
            f"reports/{campaign_id}/unsubscribed",
            params={"count": count}
        )
    
    async def get_campaign_abuse_reports(self, campaign_id: str) -> Dict:
        """Get abuse complaints"""
        return await self.client.get(f"reports/{campaign_id}/abuse-reports")
    
    async def get_campaign_ecommerce(self, campaign_id: str) -> Dict:
        """Get e-commerce performance data"""
        return await self.client.get(f"reports/{campaign_id}/ecommerce-product-activity")
    
    async def aggregate_metrics(self, campaign_ids: List[str]) -> Dict:
        """Aggregate metrics across multiple campaigns"""
        metrics = {
            "total_sends": 0,
            "total_opens": 0,
            "total_clicks": 0,
            "total_unsubscribes": 0,
            "total_bounces": 0,
            "campaigns": [],
        }
        
        for campaign_id in campaign_ids:
            try:
                report = await self.get_campaign_report(campaign_id)
                metrics["total_sends"] += report.get("emails_sent", 0)
                metrics["total_opens"] += report.get("opens", {}).get("opens_total", 0)
                metrics["total_clicks"] += report.get("clicks", {}).get("clicks_total", 0)
                metrics["total_unsubscribes"] += report.get("unsubscribed", 0)
                metrics["total_bounces"] += report.get("bounces", {}).get("hard_bounces", 0)
                metrics["campaigns"].append({
                    "id": campaign_id,
                    "open_rate": report.get("opens", {}).get("open_rate", 0),
                    "click_rate": report.get("clicks", {}).get("click_rate", 0),
                })
            except MailchimpError:
                continue
        
        # Calculate aggregate rates
        if metrics["total_sends"] > 0:
            metrics["overall_open_rate"] = metrics["total_opens"] / metrics["total_sends"]
            metrics["overall_click_rate"] = metrics["total_clicks"] / metrics["total_sends"]
            metrics["overall_unsubscribe_rate"] = metrics["total_unsubscribes"] / metrics["total_sends"]
            metrics["overall_bounce_rate"] = metrics["total_bounces"] / metrics["total_sends"]
        
        return metrics


class AutomationManager:
    """
    Manage automated email workflows
    """
    
    def __init__(self, client: MailchimpClient):
        self.client = client
    
    async def get_automations(self, count: int = 50) -> Dict:
        """Get all automations"""
        return await self.client.get("automations", params={"count": count})
    
    async def get_automation(self, workflow_id: str) -> Dict:
        """Get automation details"""
        return await self.client.get(f"automations/{workflow_id}")
    
    async def start_automation(self, workflow_id: str) -> Dict:
        """Start an automation"""
        return await self.client.post(f"automations/{workflow_id}/actions/start-all-emails")
    
    async def pause_automation(self, workflow_id: str) -> Dict:
        """Pause an automation"""
        return await self.client.post(f"automations/{workflow_id}/actions/pause-all-emails")
    
    async def get_automation_emails(self, workflow_id: str) -> Dict:
        """Get emails in an automation"""
        return await self.client.get(f"automations/{workflow_id}/emails")
    
    async def add_subscriber_to_automation(self,
                                            workflow_id: str,
                                            email_id: str,
                                            subscriber_email: str) -> Dict:
        """Add subscriber to automation queue"""
        data = {"email_address": subscriber_email}
        return await self.client.post(
            f"automations/{workflow_id}/emails/{email_id}/queue",
            data=data
        )


class TemplateManager:
    """
    Manage email templates
    """
    
    def __init__(self, client: MailchimpClient):
        self.client = client
    
    async def get_templates(self, 
                            count: int = 50,
                            template_type: str = "user") -> Dict:
        """Get templates (user, base, gallery)"""
        return await self.client.get("templates", params={
            "count": count,
            "type": template_type,
        })
    
    async def get_template(self, template_id: str) -> Dict:
        """Get template details"""
        return await self.client.get(f"templates/{template_id}")
    
    async def create_template(self, name: str, html: str, folder_id: str = None) -> Dict:
        """Create a new template"""
        data = {
            "name": name,
            "html": html,
        }
        if folder_id:
            data["folder_id"] = folder_id
        return await self.client.post("templates", data=data)
    
    async def update_template(self, template_id: str, name: str = None, html: str = None) -> Dict:
        """Update a template"""
        data = {}
        if name:
            data["name"] = name
        if html:
            data["html"] = html
        return await self.client.patch(f"templates/{template_id}", data=data)
    
    async def delete_template(self, template_id: str) -> Dict:
        """Delete a template"""
        return await self.client.delete(f"templates/{template_id}")


# ==========================================
# HIGH-LEVEL EMAIL MARKETING SERVICE
# ==========================================

class EmailMarketingService:
    """
    High-level service combining all Mailchimp managers
    """
    
    def __init__(self, api_key: str = None, server_prefix: str = None):
        self.client = MailchimpClient(api_key, server_prefix)
        self.audiences = AudienceManager(self.client)
        self.campaigns = CampaignManager(self.client)
        self.reports = ReportingManager(self.client)
        self.automations = AutomationManager(self.client)
        self.templates = TemplateManager(self.client)
    
    async def close(self):
        await self.client.close()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
    
    # ==========================================
    # CONVENIENCE METHODS
    # ==========================================
    
    async def create_and_send_campaign(self,
                                        list_id: str,
                                        subject: str,
                                        html_content: str,
                                        from_name: str,
                                        reply_to: str,
                                        preview_text: str = "",
                                        segment_id: str = None,
                                        send_now: bool = False,
                                        schedule_time: datetime = None) -> Dict:
        """Create, configure, and optionally send/schedule a campaign"""
        
        # Create campaign
        campaign = await self.campaigns.create_campaign(
            list_id=list_id,
            subject=subject,
            preview_text=preview_text,
            from_name=from_name,
            reply_to=reply_to,
            segment_id=segment_id,
        )
        
        campaign_id = campaign["id"]
        
        # Set content
        await self.campaigns.set_campaign_content(
            campaign_id=campaign_id,
            html=html_content,
        )
        
        # Send or schedule
        if send_now:
            await self.campaigns.send_campaign(campaign_id)
        elif schedule_time:
            await self.campaigns.schedule_campaign(campaign_id, schedule_time)
        
        return campaign
    
    async def get_list_health(self, list_id: str) -> Dict:
        """Get audience health metrics"""
        audience = await self.audiences.get_audience(list_id)
        stats = audience.get("stats", {})
        
        total = stats.get("member_count", 0)
        unsubscribed = stats.get("unsubscribe_count", 0)
        cleaned = stats.get("cleaned_count", 0)
        
        return {
            "list_id": list_id,
            "total_members": total,
            "active_members": total - unsubscribed - cleaned,
            "unsubscribed": unsubscribed,
            "cleaned": cleaned,
            "unsubscribe_rate": unsubscribed / total if total > 0 else 0,
            "clean_rate": cleaned / total if total > 0 else 0,
            "average_open_rate": stats.get("open_rate", 0),
            "average_click_rate": stats.get("click_rate", 0),
            "last_campaign_date": stats.get("campaign_last_sent"),
        }
    
    async def check_compliance(self, list_id: str) -> Dict:
        """Check if list meets compliance thresholds"""
        health = await self.get_list_health(list_id)
        
        # Get recent campaigns for complaint rate
        campaigns = await self.campaigns.get_campaigns(
            count=10,
            since_send_time=datetime.utcnow() - timedelta(days=30)
        )
        
        total_complaints = 0
        total_sends = 0
        
        for campaign in campaigns.get("campaigns", []):
            if campaign.get("status") == "sent":
                report = await self.reports.get_campaign_report(campaign["id"])
                total_complaints += report.get("abuse_reports", 0)
                total_sends += report.get("emails_sent", 0)
        
        complaint_rate = total_complaints / total_sends if total_sends > 0 else 0
        
        return {
            "list_id": list_id,
            "is_compliant": True,
            "metrics": {
                "bounce_rate": {
                    "value": health["clean_rate"],
                    "threshold": config.compliance.max_bounce_rate,
                    "passed": health["clean_rate"] < config.compliance.max_bounce_rate,
                },
                "complaint_rate": {
                    "value": complaint_rate,
                    "threshold": config.compliance.max_complaint_rate,
                    "passed": complaint_rate < config.compliance.max_complaint_rate,
                },
                "unsubscribe_rate": {
                    "value": health["unsubscribe_rate"],
                    "threshold": config.compliance.max_unsubscribe_rate,
                    "passed": health["unsubscribe_rate"] < config.compliance.max_unsubscribe_rate,
                },
            },
        }


# ==========================================
# EXAMPLE USAGE
# ==========================================

async def example_usage():
    """Example usage of the Email Marketing Service"""
    
    async with EmailMarketingService() as service:
        # Get audiences
        audiences = await service.audiences.get_audiences()
        print(f"Found {len(audiences.get('lists', []))} audiences")
        
        # Check compliance
        if audiences.get("lists"):
            list_id = audiences["lists"][0]["id"]
            compliance = await service.check_compliance(list_id)
            print(f"Compliance check: {compliance}")
        
        # Create and send campaign
        # campaign = await service.create_and_send_campaign(
        #     list_id="your_list_id",
        #     subject="Test Campaign",
        #     html_content="<h1>Hello World</h1>",
        #     from_name="Your Company",
        #     reply_to="hello@example.com",
        #     send_now=False,
        # )

if __name__ == "__main__":
    asyncio.run(example_usage())
