"""
Demo test scenarios for AI DevOps Co-Pilot
Demonstrates 5 different risk levels and workflow responses
"""
import asyncio
import httpx
import json
from datetime import datetime
from typing import Dict, Any

# API Configuration
API_BASE_URL = "http://localhost:8000"
WEBHOOK_ENDPOINT = f"{API_BASE_URL}/webhook/github"


class DemoScenarios:
    """Demo scenarios for testing the AI DevOps Co-Pilot"""
    
    @staticmethod
    def create_pr_payload(
        pr_number: int,
        title: str,
        author: str,
        repository: str = "demo-org/demo-repo"
    ) -> Dict[str, Any]:
        """Create a GitHub webhook payload for a PR"""
        return {
            "action": "opened",
            "pull_request": {
                "number": pr_number,
                "title": title,
                "user": {
                    "login": author
                },
                "html_url": f"https://github.com/{repository}/pull/{pr_number}",
                "created_at": datetime.utcnow().isoformat() + "Z",
                "base": {
                    "repo": {
                        "full_name": repository
                    }
                }
            }
        }
    
    @staticmethod
    async def send_webhook(payload: Dict[str, Any]) -> Dict[str, Any]:
        """Send webhook to the API"""
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    WEBHOOK_ENDPOINT,
                    json=payload,
                    headers={
                        "X-GitHub-Event": "pull_request",
                        "Content-Type": "application/json"
                    },
                    timeout=30.0
                )
                return {
                    "status_code": response.status_code,
                    "response": response.json()
                }
            except Exception as e:
                return {
                    "status_code": 0,
                    "error": str(e)
                }
    
    @staticmethod
    async def scenario_1_low_risk():
        """
        Scenario 1: LOW RISK - Documentation Update
        
        Expected Behavior:
        - Risk Score: 10-20
        - Risk Level: LOW
        - Actions: Slack notification to team channel
        """
        print("\n" + "="*80)
        print("SCENARIO 1: LOW RISK - Documentation Update")
        print("="*80)
        
        payload = DemoScenarios.create_pr_payload(
            pr_number=1001,
            title="docs: Update README with installation instructions",
            author="junior-dev"
        )
        
        print(f"\n📝 PR #{payload['pull_request']['number']}: {payload['pull_request']['title']}")
        print(f"👤 Author: {payload['pull_request']['user']['login']}")
        print(f"\n🚀 Sending webhook...")
        
        result = await DemoScenarios.send_webhook(payload)
        
        print(f"\n✅ Response Status: {result['status_code']}")
        print(f"📊 Response: {json.dumps(result.get('response', {}), indent=2)}")
        
        print("\n📋 Expected Analysis:")
        print("  - Risk Score: ~15")
        print("  - Risk Level: LOW")
        print("  - Files Changed: 1 (README.md)")
        print("  - Actions: Slack notification")
        
        return result
    
    @staticmethod
    async def scenario_2_medium_risk():
        """
        Scenario 2: MEDIUM RISK - Utility Function with Tests
        
        Expected Behavior:
        - Risk Score: 35-45
        - Risk Level: MEDIUM
        - Actions: Slack notification + Jira ticket
        """
        print("\n" + "="*80)
        print("SCENARIO 2: MEDIUM RISK - Utility Function with Tests")
        print("="*80)
        
        payload = DemoScenarios.create_pr_payload(
            pr_number=1002,
            title="feat: Add structured logging utility",
            author="mid-level-dev"
        )
        
        print(f"\n📝 PR #{payload['pull_request']['number']}: {payload['pull_request']['title']}")
        print(f"👤 Author: {payload['pull_request']['user']['login']}")
        print(f"\n🚀 Sending webhook...")
        
        result = await DemoScenarios.send_webhook(payload)
        
        print(f"\n✅ Response Status: {result['status_code']}")
        print(f"📊 Response: {json.dumps(result.get('response', {}), indent=2)}")
        
        print("\n📋 Expected Analysis:")
        print("  - Risk Score: ~40")
        print("  - Risk Level: MEDIUM")
        print("  - Files Changed: 2 (logger.js + test file)")
        print("  - Actions: Slack notification + Jira ticket")
        
        return result
    
    @staticmethod
    async def scenario_3_high_risk():
        """
        Scenario 3: HIGH RISK - Authentication Service Refactor
        
        Expected Behavior:
        - Risk Score: 60-70
        - Risk Level: HIGH
        - Actions: Slack alert + Jira ticket + Senior review request
        """
        print("\n" + "="*80)
        print("SCENARIO 3: HIGH RISK - Authentication Service Refactor")
        print("="*80)
        
        payload = DemoScenarios.create_pr_payload(
            pr_number=1003,
            title="refactor: Update JWT token validation logic",
            author="senior-dev"
        )
        
        print(f"\n📝 PR #{payload['pull_request']['number']}: {payload['pull_request']['title']}")
        print(f"👤 Author: {payload['pull_request']['user']['login']}")
        print(f"\n🚀 Sending webhook...")
        
        result = await DemoScenarios.send_webhook(payload)
        
        print(f"\n✅ Response Status: {result['status_code']}")
        print(f"📊 Response: {json.dumps(result.get('response', {}), indent=2)}")
        
        print("\n📋 Expected Analysis:")
        print("  - Risk Score: ~65")
        print("  - Risk Level: HIGH")
        print("  - Files Changed: 1 (authService.js)")
        print("  - Critical Path: YES")
        print("  - Actions: Slack alert + Jira + Senior review")
        
        return result
    
    @staticmethod
    async def scenario_4_critical_risk():
        """
        Scenario 4: CRITICAL RISK - Payment Service Without Tests
        
        Expected Behavior:
        - Risk Score: 75-85
        - Risk Level: CRITICAL
        - Actions: All actions + Deployment freeze + Manager notification
        """
        print("\n" + "="*80)
        print("SCENARIO 4: CRITICAL RISK - Payment Service Without Tests")
        print("="*80)
        
        payload = DemoScenarios.create_pr_payload(
            pr_number=1004,
            title="feat: Add payment retry logic with new env variable",
            author="junior-dev"
        )
        
        print(f"\n📝 PR #{payload['pull_request']['number']}: {payload['pull_request']['title']}")
        print(f"👤 Author: {payload['pull_request']['user']['login']}")
        print(f"\n🚀 Sending webhook...")
        
        result = await DemoScenarios.send_webhook(payload)
        
        print(f"\n✅ Response Status: {result['status_code']}")
        print(f"📊 Response: {json.dumps(result.get('response', {}), indent=2)}")
        
        print("\n📋 Expected Analysis:")
        print("  - Risk Score: ~78")
        print("  - Risk Level: CRITICAL")
        print("  - Files Changed: 2 (paymentService.js + config)")
        print("  - Critical Path: YES")
        print("  - Missing Tests: YES")
        print("  - Config Changed: YES")
        print("  - Env Variable: PAYMENT_GATEWAY_URL")
        print("  - Actions: Slack alert + Jira + Senior review + Deployment freeze + Manager notification")
        
        return result
    
    @staticmethod
    async def scenario_5_edge_case():
        """
        Scenario 5: EDGE CASE - Multiple Services Impact
        
        Expected Behavior:
        - Risk Score: 55-65
        - Risk Level: HIGH
        - High dependency impact
        """
        print("\n" + "="*80)
        print("SCENARIO 5: EDGE CASE - Multiple Services Impact")
        print("="*80)
        
        payload = DemoScenarios.create_pr_payload(
            pr_number=1005,
            title="refactor: Update shared API client library",
            author="senior-dev"
        )
        
        print(f"\n📝 PR #{payload['pull_request']['number']}: {payload['pull_request']['title']}")
        print(f"👤 Author: {payload['pull_request']['user']['login']}")
        print(f"\n🚀 Sending webhook...")
        
        result = await DemoScenarios.send_webhook(payload)
        
        print(f"\n✅ Response Status: {result['status_code']}")
        print(f"📊 Response: {json.dumps(result.get('response', {}), indent=2)}")
        
        print("\n📋 Expected Analysis:")
        print("  - Risk Score: ~60")
        print("  - Risk Level: HIGH")
        print("  - Affected Services: Multiple (payment, order, notification)")
        print("  - Dependency Impact: High (11 transitive dependencies)")
        print("  - Actions: Slack alert + Jira + Senior review")
        
        return result


async def run_all_scenarios():
    """Run all demo scenarios"""
    print("\n" + "="*80)
    print("AI DEVOPS CO-PILOT - DEMO SCENARIOS")
    print("="*80)
    print("\nThis demo will test 5 different scenarios:")
    print("1. LOW RISK - Documentation update")
    print("2. MEDIUM RISK - Utility function with tests")
    print("3. HIGH RISK - Authentication service refactor")
    print("4. CRITICAL RISK - Payment service without tests")
    print("5. EDGE CASE - Multiple services impact")
    print("\n" + "="*80)
    
    # Check if API is running
    print("\n🔍 Checking API availability...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{API_BASE_URL}/health", timeout=5.0)
            if response.status_code == 200:
                print("✅ API is running")
            else:
                print(f"⚠️ API returned status code: {response.status_code}")
    except Exception as e:
        print(f"❌ API is not available: {e}")
        print("\n💡 Please start the backend first:")
        print("   cd backend")
        print("   uvicorn app.main:app --reload")
        return
    
    # Run scenarios
    scenarios = [
        DemoScenarios.scenario_1_low_risk,
        DemoScenarios.scenario_2_medium_risk,
        DemoScenarios.scenario_3_high_risk,
        DemoScenarios.scenario_4_critical_risk,
        DemoScenarios.scenario_5_edge_case
    ]
    
    results = []
    for i, scenario in enumerate(scenarios, 1):
        try:
            result = await scenario()
            results.append(result)
            
            # Wait between scenarios
            if i < len(scenarios):
                print("\n⏳ Waiting 3 seconds before next scenario...")
                await asyncio.sleep(3)
        except Exception as e:
            print(f"\n❌ Error in scenario {i}: {e}")
            results.append({"error": str(e)})
    
    # Summary
    print("\n" + "="*80)
    print("DEMO SUMMARY")
    print("="*80)
    print(f"\nTotal Scenarios: {len(scenarios)}")
    print(f"Successful: {sum(1 for r in results if r.get('status_code') == 200)}")
    print(f"Failed: {sum(1 for r in results if r.get('status_code') != 200)}")
    
    print("\n✅ Demo completed!")
    print("\n💡 Next steps:")
    print("   1. Check the backend logs to see the analysis pipeline")
    print("   2. Open the Streamlit dashboard to visualize results")
    print("   3. Check Slack/Jira for triggered actions (if configured)")


async def run_single_scenario(scenario_number: int):
    """Run a single scenario by number"""
    scenarios = {
        1: DemoScenarios.scenario_1_low_risk,
        2: DemoScenarios.scenario_2_medium_risk,
        3: DemoScenarios.scenario_3_high_risk,
        4: DemoScenarios.scenario_4_critical_risk,
        5: DemoScenarios.scenario_5_edge_case
    }
    
    if scenario_number not in scenarios:
        print(f"❌ Invalid scenario number: {scenario_number}")
        print(f"Available scenarios: 1-5")
        return
    
    await scenarios[scenario_number]()


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Run specific scenario
        try:
            scenario_num = int(sys.argv[1])
            asyncio.run(run_single_scenario(scenario_num))
        except ValueError:
            print("❌ Invalid scenario number. Use: python test_scenarios.py [1-5]")
    else:
        # Run all scenarios
        asyncio.run(run_all_scenarios())

# Made with Bob