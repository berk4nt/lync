"""
GitHub OAuth endpoints for repository access
"""
import logging
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import RedirectResponse
import httpx

from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth/github", tags=["GitHub OAuth"])


@router.get("/login")
async def github_login(redirect_uri: Optional[str] = None):
    """
    Initiate GitHub OAuth flow
    
    Query Parameters:
        redirect_uri: Optional redirect URI after authentication
    """
    # GitHub OAuth authorization URL
    github_auth_url = "https://github.com/login/oauth/authorize"
    
    # OAuth parameters
    params = {
        "client_id": settings.GITHUB_CLIENT_ID,
        "redirect_uri": settings.GITHUB_OAUTH_REDIRECT_URI,
        "scope": "repo,read:user,user:email",  # Permissions needed
        "state": redirect_uri or "/"  # Store redirect URI in state
    }
    
    # Build authorization URL
    auth_url = f"{github_auth_url}?{'&'.join(f'{k}={v}' for k, v in params.items())}"
    
    logger.info(f"Redirecting to GitHub OAuth: {auth_url}")
    return RedirectResponse(url=auth_url)


@router.get("/callback")
async def github_callback(
    code: str = Query(..., description="OAuth authorization code"),
    state: Optional[str] = Query(None, description="State parameter")
):
    """
    GitHub OAuth callback endpoint
    
    Query Parameters:
        code: Authorization code from GitHub
        state: State parameter (contains redirect URI)
    """
    if not code:
        raise HTTPException(status_code=400, detail="Missing authorization code")
    
    # Exchange code for access token
    token_url = "https://github.com/login/oauth/access_token"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                token_url,
                json={
                    "client_id": settings.GITHUB_CLIENT_ID,
                    "client_secret": settings.GITHUB_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": settings.GITHUB_OAUTH_REDIRECT_URI
                },
                headers={"Accept": "application/json"},
                timeout=30.0
            )
            response.raise_for_status()
            
            data = response.json()
            access_token = data.get("access_token")
            
            if not access_token:
                raise HTTPException(status_code=400, detail="Failed to get access token")
            
            logger.info("GitHub OAuth successful")
            
            # Get user info
            user_info = await get_github_user(access_token)
            
            # Return token and user info
            # In production, you'd store this in a session or JWT
            return {
                "access_token": access_token,
                "token_type": "bearer",
                "scope": data.get("scope", ""),
                "user": user_info,
                "redirect_uri": state or "/"
            }
            
        except httpx.HTTPError as e:
            logger.error(f"GitHub OAuth failed: {e}")
            raise HTTPException(status_code=500, detail="GitHub OAuth failed")


@router.get("/user")
async def get_current_user(token: str = Query(..., description="GitHub access token")):
    """
    Get current GitHub user info
    
    Query Parameters:
        token: GitHub access token
    """
    user_info = await get_github_user(token)
    return user_info


@router.get("/repos")
async def list_user_repos(
    token: str = Query(..., description="GitHub access token"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(30, ge=1, le=100, description="Results per page")
):
    """
    List user's GitHub repositories
    
    Query Parameters:
        token: GitHub access token
        page: Page number
        per_page: Results per page
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.GITHUB_API_URL}/user/repos",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3+json"
                },
                params={
                    "page": page,
                    "per_page": per_page,
                    "sort": "updated",
                    "direction": "desc"
                },
                timeout=30.0
            )
            response.raise_for_status()
            
            repos = response.json()
            
            # Format repository data
            formatted_repos = [
                {
                    "id": repo["id"],
                    "name": repo["name"],
                    "full_name": repo["full_name"],
                    "description": repo.get("description"),
                    "private": repo["private"],
                    "html_url": repo["html_url"],
                    "clone_url": repo["clone_url"],
                    "default_branch": repo["default_branch"],
                    "language": repo.get("language"),
                    "updated_at": repo["updated_at"]
                }
                for repo in repos
            ]
            
            return {
                "repositories": formatted_repos,
                "page": page,
                "per_page": per_page,
                "total": len(formatted_repos)
            }
            
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch repositories: {e}")
            raise HTTPException(status_code=500, detail="Failed to fetch repositories")


@router.get("/repos/{owner}/{repo}/pulls")
async def list_pull_requests(
    owner: str,
    repo: str,
    token: str = Query(..., description="GitHub access token"),
    state: str = Query("open", description="PR state: open, closed, all"),
    page: int = Query(1, ge=1),
    per_page: int = Query(30, ge=1, le=100)
):
    """
    List pull requests for a repository
    
    Path Parameters:
        owner: Repository owner
        repo: Repository name
        
    Query Parameters:
        token: GitHub access token
        state: PR state (open, closed, all)
        page: Page number
        per_page: Results per page
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.GITHUB_API_URL}/repos/{owner}/{repo}/pulls",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3+json"
                },
                params={
                    "state": state,
                    "page": page,
                    "per_page": per_page,
                    "sort": "updated",
                    "direction": "desc"
                },
                timeout=30.0
            )
            response.raise_for_status()
            
            pulls = response.json()
            
            # Format PR data
            formatted_pulls = [
                {
                    "number": pr["number"],
                    "title": pr["title"],
                    "state": pr["state"],
                    "user": {
                        "login": pr["user"]["login"],
                        "avatar_url": pr["user"]["avatar_url"]
                    },
                    "created_at": pr["created_at"],
                    "updated_at": pr["updated_at"],
                    "html_url": pr["html_url"],
                    "head": {
                        "ref": pr["head"]["ref"],
                        "sha": pr["head"]["sha"]
                    },
                    "base": {
                        "ref": pr["base"]["ref"],
                        "sha": pr["base"]["sha"]
                    }
                }
                for pr in pulls
            ]
            
            return {
                "pull_requests": formatted_pulls,
                "page": page,
                "per_page": per_page,
                "total": len(formatted_pulls)
            }
            
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch pull requests: {e}")
            raise HTTPException(status_code=500, detail="Failed to fetch pull requests")


async def get_github_user(token: str) -> dict:
    """
    Get GitHub user information
    
    Args:
        token: GitHub access token
        
    Returns:
        User information dictionary
    """
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{settings.GITHUB_API_URL}/user",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3+json"
                },
                timeout=30.0
            )
            response.raise_for_status()
            
            user = response.json()
            
            return {
                "id": user["id"],
                "login": user["login"],
                "name": user.get("name"),
                "email": user.get("email"),
                "avatar_url": user["avatar_url"],
                "html_url": user["html_url"],
                "bio": user.get("bio"),
                "company": user.get("company"),
                "location": user.get("location")
            }
            
        except httpx.HTTPError as e:
            logger.error(f"Failed to fetch user info: {e}")
            raise HTTPException(status_code=500, detail="Failed to fetch user info")


# Made with Bob