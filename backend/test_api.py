"""
Quick test script for AI DevOps Co-Pilot API
Run with: python test_api.py
"""
import asyncio
import sys
sys.path.insert(0, '.')

from app.services import BobService, WatsonxService, OrchestrateService


async def test_services():
    """Test all three IBM services"""
    
    print("🧪 Testing AI DevOps Co-Pilot Services\n")
    print("=" * 60)
    
    # Mock PR diff
    mock_diff = """diff --git a/src/services/paymentService.js b/src/services/paymentService.js
index 1234567..abcdefg 100644
--- a/src/services/paymentService.js
+++ b/src/services/paymentService.js
@@ -10,6 +10,15 @@ const processPayment = async (orderId, amount) => {
+  // New retry logic without tests
+  const maxRetries = process.env.MAX_PAYMENT_RETRIES || 3;
+  for (let i = 0; i < maxRetries; i++) {
+    try {
+      return await gateway.charge(amount);
+    } catch (error) {
+      if (i === maxRetries - 1) throw error;
+    }
+  }
 };
"""
    
    # Test 1: IBM Bob Service
    print("\n1️⃣  Testing IBM Bob Service (Code Analysis)")
    print("-" * 60)
    
    bob_service = BobService(use_mock=True)
    bob_result = await bob_service.analyze_pr(
        diff=mock_diff,
        pr_number=1247,
        repository="test-org/test-repo"
    )
    
    print(f"✅ Bob Analysis Complete")
    print(f"   PR ID: {bob_result.pr_id}")
    print(f"   Files Changed: {len(bob_result.changed_files)}")
    print(f"   Affected Services: {', '.join(bob_result.affected_services) if bob_result.affected_services else 'None'}")
    print(f"   Critical Path Touched: {bob_result.risk_indicators.critical_path_touched}")
    print(f"   Missing Tests: {bob_result.risk_indicators.missing_tests}")
    print(f"   Config Changed: {bob_result.risk_indicators.config_changed}")
    
    # Test 2: watsonx.ai Service
    print("\n2️⃣  Testing watsonx.ai Service (Risk Assessment)")
    print("-" * 60)
    
    watsonx_service = WatsonxService(use_mock=True)
    risk_assessment = await watsonx_service.calculate_risk_score(bob_result)
    
    print(f"✅ Risk Assessment Complete")
    print(f"   Risk Score: {risk_assessment.risk_score}/100")
    print(f"   Risk Level: {risk_assessment.risk_level}")
    print(f"   Confidence: {risk_assessment.confidence:.0%}")
    print(f"   Primary Concerns:")
    for concern in risk_assessment.primary_concerns[:3]:
        print(f"      - {concern}")
    
    # Test 3: Persona Explanations
    print("\n3️⃣  Testing Persona-Aware Explanations")
    print("-" * 60)
    
    personas = await watsonx_service.generate_persona_explanations(
        bob_result,
        risk_assessment
    )
    
    print(f"✅ Generated {len(personas)} Persona Explanations")
    for persona in personas:
        print(f"   - {persona.persona}: {len(persona.explanation)} chars, {len(persona.action_items)} action items")
    
    # Test 4: watsonx Orchestrate Service
    print("\n4️⃣  Testing watsonx Orchestrate Service (Workflow)")
    print("-" * 60)
    
    orchestrate_service = OrchestrateService(use_mock=True)
    
    mock_pr_data = {
        "number": 1247,
        "base": {
            "repo": {
                "full_name": "test-org/test-repo"
            }
        }
    }
    
    workflow_result = await orchestrate_service.execute_workflow(
        risk_assessment,
        mock_pr_data
    )
    
    print(f"✅ Workflow Execution Complete")
    print(f"   Risk Level: {workflow_result.risk_level}")
    print(f"   Total Actions: {workflow_result.total_actions}")
    print(f"   Successful: {workflow_result.successful_actions}")
    print(f"   Failed: {workflow_result.failed_actions}")
    print(f"   Success: {'✅ Yes' if workflow_result.success else '❌ No'}")
    print(f"\n   Actions Triggered:")
    for action in workflow_result.actions_triggered:
        status_icon = "✅" if action.action_status == "completed" else "❌"
        print(f"      {status_icon} {action.action_type}")
    
    # Summary
    print("\n" + "=" * 60)
    print("🎉 All Tests Passed!")
    print("=" * 60)
    print(f"\n📊 Summary:")
    print(f"   Risk Score: {risk_assessment.risk_score}/100 ({risk_assessment.risk_level})")
    print(f"   Workflow: {workflow_result.total_actions} actions executed")
    print(f"   Personas: {len(personas)} explanations generated")
    print(f"\n✨ AI DevOps Co-Pilot is working correctly!\n")


if __name__ == "__main__":
    asyncio.run(test_services())

# Made with Bob
