"""
watsonx.ai Service - AI Insight Layer
Provides risk scoring and persona-aware explanations
"""
import logging
from typing import List
import httpx

from app.config import settings
from app.models.pr_analysis import BobAnalysisResult
from app.models.risk_assessment import RiskAssessment, PersonaExplanation

logger = logging.getLogger(__name__)


class WatsonxService:
    """
    watsonx.ai service for risk assessment and persona-aware explanations
    Supports both mock and real API modes
    """
    
    def __init__(self, use_mock: bool | None = None):
        """
        Initialize watsonx.ai service
        
        Args:
            use_mock: Whether to use mock implementation. If None, uses settings.USE_MOCK_SERVICES
        """
        self.use_mock = use_mock if use_mock is not None else settings.USE_MOCK_SERVICES
        self.api_key = settings.WATSONX_API_KEY
        self.project_id = settings.WATSONX_PROJECT_ID
        self.api_url = settings.WATSONX_URL
        
        logger.info(f"WatsonxService initialized (mock_mode={self.use_mock})")
    
    async def calculate_risk_score(
        self,
        bob_result: BobAnalysisResult,
        diff_summary: str = ""
    ) -> RiskAssessment:
        """
        Calculate risk score based on Bob analysis
        
        Args:
            bob_result: Analysis result from IBM Bob
            diff_summary: Optional summary of the diff
            
        Returns:
            RiskAssessment with score and concerns
        """
        if self.use_mock:
            return self._mock_risk_calculation(bob_result, diff_summary)
        else:
            return await self._real_watsonx_api(bob_result, diff_summary)
    
    async def generate_persona_explanations(
        self,
        bob_result: BobAnalysisResult,
        risk_assessment: RiskAssessment
    ) -> List[PersonaExplanation]:
        """
        Generate persona-specific explanations
        
        Args:
            bob_result: Analysis result from IBM Bob
            risk_assessment: Risk assessment result
            
        Returns:
            List of PersonaExplanation for different personas
        """
        return [
            self._generate_junior_dev_explanation(bob_result, risk_assessment),
            self._generate_senior_dev_explanation(bob_result, risk_assessment),
            self._generate_manager_explanation(bob_result, risk_assessment),
            self._generate_sre_explanation(bob_result, risk_assessment)
        ]
    
    def _mock_risk_calculation(
        self,
        bob_result: BobAnalysisResult,
        diff_summary: str
    ) -> RiskAssessment:
        """
        Mock implementation of risk scoring
        Uses deterministic algorithm based on risk indicators
        """
        logger.info(f"Mock calculating risk score for {bob_result.pr_id}")
        
        indicators = bob_result.risk_indicators
        
        # Calculate base score using weighted indicators
        base_score = 0
        
        if indicators.critical_path_touched:
            base_score += settings.RISK_WEIGHT_CRITICAL_PATH
        
        if indicators.missing_tests:
            base_score += settings.RISK_WEIGHT_MISSING_TESTS
        
        if indicators.config_changed:
            base_score += settings.RISK_WEIGHT_CONFIG_CHANGED
        
        if bob_result.dependency_impact.transitive > 5:
            base_score += settings.RISK_WEIGHT_HIGH_DEPENDENCY
        
        if len(indicators.env_variable_changed) > 0:
            base_score += settings.RISK_WEIGHT_ENV_VARIABLE
        
        # Additional factors
        if len(bob_result.changed_files) > 10:
            base_score += 5  # Many files changed
        
        total_lines = sum(f.lines_added + f.lines_removed for f in bob_result.changed_files)
        if total_lines > 200:
            base_score += 10  # Large change
        
        # Normalize to 0-100
        risk_score = min(base_score, 100)
        
        # Determine risk level
        if risk_score <= settings.RISK_THRESHOLD_LOW:
            risk_level = "LOW"
        elif risk_score <= settings.RISK_THRESHOLD_MEDIUM:
            risk_level = "MEDIUM"
        elif risk_score <= settings.RISK_THRESHOLD_HIGH:
            risk_level = "HIGH"
        else:
            risk_level = "CRITICAL"
        
        # Generate concerns
        concerns = self._generate_concerns(bob_result, indicators)
        
        # Calculate confidence (mock: based on data completeness)
        confidence = self._calculate_confidence(bob_result)
        
        logger.info(f"Risk score calculated: {risk_score} ({risk_level}), confidence: {confidence}")
        
        return RiskAssessment(
            risk_score=risk_score,
            risk_level=risk_level,
            primary_concerns=concerns,
            confidence=confidence
        )
    
    async def _real_watsonx_api(
        self,
        bob_result: BobAnalysisResult,
        diff_summary: str
    ) -> RiskAssessment:
        """
        Real watsonx.ai API implementation
        """
        logger.info(f"Calling real watsonx.ai API for {bob_result.pr_id}")
        
        # Prepare prompt for LLM
        prompt = self._build_risk_assessment_prompt(bob_result, diff_summary)
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.api_url}/ml/v1/text/generation",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model_id": "ibm/granite-13b-chat-v2",
                        "input": prompt,
                        "parameters": {
                            "max_new_tokens": 500,
                            "temperature": 0.3
                        },
                        "project_id": self.project_id
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                # Parse LLM response and convert to RiskAssessment
                return self._parse_llm_response(data)
                
            except httpx.HTTPError as e:
                logger.error(f"watsonx.ai API error: {e}")
                # Fallback to mock on API error
                logger.warning("Falling back to mock risk calculation")
                return self._mock_risk_calculation(bob_result, diff_summary)
    
    def _generate_concerns(
        self,
        bob_result: BobAnalysisResult,
        indicators
    ) -> List[str]:
        """Generate list of primary concerns"""
        concerns = []
        
        if indicators.critical_path_touched:
            critical_files = [f.path for f in bob_result.changed_files 
                            if f.type == "core_business_logic"]
            concerns.append(
                f"Critical business logic modified in {len(critical_files)} file(s)"
            )
        
        if indicators.missing_tests:
            concerns.append(
                "No test coverage for code changes"
            )
        
        if indicators.config_changed:
            config_files = [f.path for f in bob_result.changed_files if f.type == "config"]
            concerns.append(
                f"Configuration changes detected in {len(config_files)} file(s)"
            )
        
        if len(indicators.env_variable_changed) > 0:
            concerns.append(
                f"Environment variables changed: {', '.join(indicators.env_variable_changed[:3])}"
            )
        
        if bob_result.dependency_impact.transitive > 10:
            concerns.append(
                f"High dependency impact ({bob_result.dependency_impact.transitive} transitive dependencies)"
            )
        
        if len(bob_result.affected_services) > 3:
            concerns.append(
                f"Multiple services affected: {', '.join(bob_result.affected_services[:3])}"
            )
        
        return concerns[:5]  # Limit to top 5 concerns
    
    def _calculate_confidence(self, bob_result: BobAnalysisResult) -> float:
        """Calculate confidence level based on data completeness"""
        confidence = 0.7  # Base confidence
        
        # Increase confidence if we have good data
        if len(bob_result.changed_files) > 0:
            confidence += 0.1
        
        if bob_result.dependency_impact.direct > 0:
            confidence += 0.1
        
        if len(bob_result.affected_services) > 0:
            confidence += 0.05
        
        return min(confidence, 0.95)  # Cap at 0.95
    
    def _generate_junior_dev_explanation(
        self,
        bob_result: BobAnalysisResult,
        risk: RiskAssessment
    ) -> PersonaExplanation:
        """Generate explanation for junior developers"""
        
        explanation = f"""🎓 **For Junior Developers**

This PR has a risk score of **{risk.risk_score}/100** ({risk.risk_level} risk).

**What to review:**
"""
        
        # List files to review
        for file in bob_result.changed_files[:5]:
            explanation += f"\n- `{file.path}` ({file.lines_added}+ / {file.lines_removed}- lines)"
        
        explanation += "\n\n**Key concerns:**\n"
        for concern in risk.primary_concerns[:3]:
            explanation += f"- {concern}\n"
        
        explanation += """
**Common pitfalls to avoid:**
- Always add tests for new functionality
- Check if environment variables are documented
- Verify error handling is in place
- Review the impact on existing features

**Learning resources:**
- [Testing Best Practices](https://docs.example.com/testing)
- [Safe Deployment Guide](https://docs.example.com/deployment)
"""
        
        action_items = [
            "Review the changed files listed above",
            "Add tests if missing",
            "Ask a senior developer for code review",
            "Check documentation for affected features"
        ]
        
        return PersonaExplanation(
            persona="junior_developer",
            explanation=explanation.strip(),
            action_items=action_items
        )
    
    def _generate_senior_dev_explanation(
        self,
        bob_result: BobAnalysisResult,
        risk: RiskAssessment
    ) -> PersonaExplanation:
        """Generate explanation for senior developers"""
        
        explanation = f"""👨‍💻 **Technical Analysis**

**Risk Assessment:** {risk.risk_score}/100 ({risk.risk_level})
**Confidence:** {risk.confidence:.0%}

**Architectural Impact:**
"""
        
        if len(bob_result.affected_services) > 0:
            explanation += f"\n- Affected services: {', '.join(bob_result.affected_services)}"
        
        explanation += f"\n- Dependency impact: {bob_result.dependency_impact.direct} direct, {bob_result.dependency_impact.transitive} transitive"
        
        explanation += "\n\n**Risk Factors:**\n"
        for concern in risk.primary_concerns:
            explanation += f"- {concern}\n"
        
        explanation += "\n**Regression Risk Analysis:**\n"
        
        if bob_result.risk_indicators.critical_path_touched:
            explanation += "- ⚠️ Critical path modifications detected\n"
        
        if bob_result.risk_indicators.missing_tests:
            explanation += "- ⚠️ Test coverage gap identified\n"
        
        if bob_result.risk_indicators.config_changed:
            explanation += "- ⚠️ Configuration changes require staging validation\n"
        
        explanation += """
**Recommended Actions:**
- Review dependency graph for cascading effects
- Consider feature flags for gradual rollout
- Plan rollback strategy
"""
        
        action_items = [
            "Review architectural implications",
            "Assess regression risk",
            "Plan deployment strategy",
            "Consider feature flags or canary deployment"
        ]
        
        return PersonaExplanation(
            persona="senior_developer",
            explanation=explanation.strip(),
            action_items=action_items
        )
    
    def _generate_manager_explanation(
        self,
        bob_result: BobAnalysisResult,
        risk: RiskAssessment
    ) -> PersonaExplanation:
        """Generate explanation for engineering managers"""
        
        explanation = f"""📊 **Management Summary**

**Risk Level:** {risk.risk_level} ({risk.risk_score}/100)
**PR:** {bob_result.pr_id} in {bob_result.repository}

**Business Impact:**
"""
        
        if risk.risk_level in ["HIGH", "CRITICAL"]:
            explanation += "\n⚠️ **High-risk deployment** - Recommend additional review and staged rollout\n"
        elif risk.risk_level == "MEDIUM":
            explanation += "\n⚡ **Moderate risk** - Standard review process sufficient\n"
        else:
            explanation += "\n✅ **Low risk** - Can proceed with normal deployment\n"
        
        explanation += f"\n**Scope:**\n"
        explanation += f"- Files changed: {len(bob_result.changed_files)}\n"
        explanation += f"- Services affected: {len(bob_result.affected_services)}\n"
        
        total_lines = sum(f.lines_added + f.lines_removed for f in bob_result.changed_files)
        explanation += f"- Lines of code: {total_lines}\n"
        
        explanation += "\n**Key Concerns:**\n"
        for concern in risk.primary_concerns[:3]:
            explanation += f"- {concern}\n"
        
        # Estimate resolution time
        if risk.risk_level == "CRITICAL":
            time_estimate = "4-8 hours"
        elif risk.risk_level == "HIGH":
            time_estimate = "2-4 hours"
        elif risk.risk_level == "MEDIUM":
            time_estimate = "1-2 hours"
        else:
            time_estimate = "< 1 hour"
        
        explanation += f"\n**Estimated Resolution Time:** {time_estimate}\n"
        
        explanation += "\n**Deployment Recommendation:**\n"
        if risk.risk_level in ["HIGH", "CRITICAL"]:
            explanation += "- Deploy during low-traffic window\n"
            explanation += "- Have rollback plan ready\n"
            explanation += "- Monitor closely for 24 hours\n"
        else:
            explanation += "- Standard deployment process\n"
            explanation += "- Normal monitoring\n"
        
        action_items = [
            f"Review risk assessment ({risk.risk_level})",
            "Allocate appropriate review resources",
            "Plan deployment timing",
            "Ensure monitoring is in place"
        ]
        
        return PersonaExplanation(
            persona="engineering_manager",
            explanation=explanation.strip(),
            action_items=action_items
        )
    
    def _generate_sre_explanation(
        self,
        bob_result: BobAnalysisResult,
        risk: RiskAssessment
    ) -> PersonaExplanation:
        """Generate explanation for SRE/On-call engineers"""
        
        explanation = f"""🚨 **SRE / On-Call Alert**

**Risk Level:** {risk.risk_level} ({risk.risk_score}/100)
**PR:** {bob_result.pr_id}

**Operational Impact:**
"""
        
        if len(bob_result.affected_services) > 0:
            explanation += f"\n**Affected Services:** {', '.join(bob_result.affected_services)}\n"
        
        explanation += "\n**Monitoring Points:**\n"
        
        if bob_result.risk_indicators.critical_path_touched:
            explanation += "- Monitor error rates in critical paths\n"
            explanation += "- Watch for increased latency\n"
        
        if bob_result.risk_indicators.config_changed:
            explanation += "- Verify configuration in all environments\n"
            explanation += "- Check for config drift\n"
        
        if len(bob_result.risk_indicators.env_variable_changed) > 0:
            explanation += f"- Validate environment variables: {', '.join(bob_result.risk_indicators.env_variable_changed[:3])}\n"
        
        explanation += "\n**Rollback Procedure:**\n"
        explanation += f"1. Revert PR #{bob_result.pr_id.split('-')[1]}\n"
        explanation += "2. Redeploy previous version\n"
        explanation += "3. Verify service health\n"
        explanation += "4. Clear caches if necessary\n"
        
        explanation += "\n**Alert Configuration:**\n"
        if risk.risk_level in ["HIGH", "CRITICAL"]:
            explanation += "- Set up enhanced monitoring\n"
            explanation += "- Lower alert thresholds temporarily\n"
            explanation += "- Enable detailed logging\n"
        else:
            explanation += "- Standard monitoring sufficient\n"
        
        explanation += "\n**Incident Response:**\n"
        if risk.risk_level == "CRITICAL":
            explanation += "- Have on-call engineer ready\n"
            explanation += "- Prepare incident channel\n"
            explanation += "- Document rollback steps\n"
        
        action_items = [
            "Review affected services and dependencies",
            "Set up monitoring and alerts",
            "Prepare rollback procedure",
            "Brief on-call team about changes"
        ]
        
        return PersonaExplanation(
            persona="sre",
            explanation=explanation.strip(),
            action_items=action_items
        )
    
    def _build_risk_assessment_prompt(
        self,
        bob_result: BobAnalysisResult,
        diff_summary: str
    ) -> str:
        """Build prompt for watsonx.ai LLM"""
        
        prompt = f"""You are an expert DevOps risk analyzer. Analyze this pull request and provide a risk assessment.

Pull Request: {bob_result.pr_id}
Repository: {bob_result.repository}

Structured Analysis:
- Critical path touched: {bob_result.risk_indicators.critical_path_touched}
- Missing tests: {bob_result.risk_indicators.missing_tests}
- Config changed: {bob_result.risk_indicators.config_changed}
- Dependency impact: {bob_result.dependency_impact.direct} direct, {bob_result.dependency_impact.transitive} transitive
- Files changed: {len(bob_result.changed_files)}
- Services affected: {', '.join(bob_result.affected_services) if bob_result.affected_services else 'None'}

Diff Summary: {diff_summary}

Provide a risk assessment with:
1. Risk score (0-100)
2. Risk level (LOW/MEDIUM/HIGH/CRITICAL)
3. Primary concerns (list)
4. Confidence (0-1)

Output as JSON.
"""
        return prompt
    
    def _parse_llm_response(self, response: dict) -> RiskAssessment:
        """Parse LLM response into RiskAssessment"""
        # TODO: Implement proper JSON parsing from LLM response
        # For now, return a default assessment
        return RiskAssessment(
            risk_score=50,
            risk_level="MEDIUM",
            primary_concerns=["LLM response parsing not yet implemented"],
            confidence=0.5
        )

# Made with Bob
