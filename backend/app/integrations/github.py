"""
GitHub API client for PR interactions
"""
import logging
from typing import Optional
import httpx

from app.config import settings

logger = logging.getLogger(__name__)


class GitHubClient:
    """
    GitHub API client for interacting with pull requests
    """
    
    def __init__(self, token: Optional[str] = None):
        """
        Initialize GitHub client
        
        Args:
            token: GitHub personal access token. If None, uses settings.GITHUB_TOKEN
        """
        self.token = token or settings.GITHUB_TOKEN
        self.base_url = settings.GITHUB_API_URL
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
    
    async def post_comment(
        self,
        repository: str,
        pr_number: int,
        body: str
    ) -> dict:
        """
        Post a comment on a pull request
        
        Args:
            repository: Repository name (e.g., "owner/repo")
            pr_number: Pull request number
            body: Comment body (markdown supported)
            
        Returns:
            Comment data from GitHub API
        """
        url = f"{self.base_url}/repos/{repository}/issues/{pr_number}/comments"
        
        logger.info(f"Posting comment to PR #{pr_number} in {repository}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json={"body": body},
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Comment posted successfully: {data.get('id')}")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to post comment: {e}")
                raise
    
    async def update_status(
        self,
        repository: str,
        sha: str,
        state: str,
        description: str,
        context: str = "AI DevOps Co-Pilot"
    ) -> dict:
        """
        Update commit status
        
        Args:
            repository: Repository name
            sha: Commit SHA
            state: Status state (pending, success, failure, error)
            description: Status description
            context: Status context (appears in GitHub UI)
            
        Returns:
            Status data from GitHub API
        """
        url = f"{self.base_url}/repos/{repository}/statuses/{sha}"
        
        logger.info(f"Updating status for {sha[:7]} to {state}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json={
                        "state": state,
                        "description": description,
                        "context": context
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Status updated successfully")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to update status: {e}")
                raise
    
    async def request_reviewers(
        self,
        repository: str,
        pr_number: int,
        reviewers: list[str]
    ) -> dict:
        """
        Request reviewers for a pull request
        
        Args:
            repository: Repository name
            pr_number: Pull request number
            reviewers: List of GitHub usernames
            
        Returns:
            PR data from GitHub API
        """
        url = f"{self.base_url}/repos/{repository}/pulls/{pr_number}/requested_reviewers"
        
        logger.info(f"Requesting {len(reviewers)} reviewers for PR #{pr_number}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json={"reviewers": reviewers},
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Reviewers requested successfully")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to request reviewers: {e}")
                raise
    
    async def get_pr_diff(
        self,
        repository: str,
        pr_number: int
    ) -> str:
        """
        Get pull request diff
        
        Args:
            repository: Repository name
            pr_number: Pull request number
            
        Returns:
            Diff content as string
        """
        url = f"{self.base_url}/repos/{repository}/pulls/{pr_number}"
        
        logger.info(f"Fetching diff for PR #{pr_number}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    url,
                    headers={
                        **self.headers,
                        "Accept": "application/vnd.github.v3.diff"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                
                diff = response.text
                logger.info(f"Diff fetched: {len(diff)} bytes")
                return diff
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to fetch diff: {e}")
                raise
    
    async def create_deployment_status(
        self,
        repository: str,
        deployment_id: int,
        state: str,
        description: str = ""
    ) -> dict:
        """
        Create deployment status (for deployment freeze)
        
        Args:
            repository: Repository name
            deployment_id: Deployment ID
            state: Status (pending, success, failure, error, inactive)
            description: Status description
            
        Returns:
            Deployment status data
        """
        url = f"{self.base_url}/repos/{repository}/deployments/{deployment_id}/statuses"
        
        logger.info(f"Creating deployment status: {state}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json={
                        "state": state,
                        "description": description
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Deployment status created")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to create deployment status: {e}")
                raise
    
    async def add_labels(
        self,
        repository: str,
        pr_number: int,
        labels: list[str]
    ) -> dict:
        """
        Add labels to a pull request
        
        Args:
            repository: Repository name
            pr_number: Pull request number
            labels: List of label names
            
        Returns:
            Updated labels data
        """
        url = f"{self.base_url}/repos/{repository}/issues/{pr_number}/labels"
        
        logger.info(f"Adding labels to PR #{pr_number}: {labels}")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    url,
                    headers=self.headers,
                    json={"labels": labels},
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                logger.info(f"Labels added successfully")
                return data
                
            except httpx.HTTPError as e:
                logger.error(f"Failed to add labels: {e}")
                raise

# Made with Bob
