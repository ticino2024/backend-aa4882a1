"""Tests for project endpoints."""

import pytest
from httpx import AsyncClient


class TestProjects:
    """Test project endpoints."""
    
    async def test_create_project(self, client: AsyncClient, auth_headers):
        """Test project creation."""
        project_data = {
            "name": "Test Project",
            "description": "A test project"
        }
        
        response = await client.post(
            "/api/v1/projects",
            json=project_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == project_data["name"]
        assert data["description"] == project_data["description"]
        assert "id" in data
    
    async def test_list_projects(self, client: AsyncClient, auth_headers):
        """Test listing projects."""
        # Create a project first
        project_data = {
            "name": "Test Project",
            "description": "A test project"
        }
        await client.post(
            "/api/v1/projects",
            json=project_data,
            headers=auth_headers
        )
        
        # List projects
        response = await client.get("/api/v1/projects", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert "total" in data
        assert len(data["projects"]) > 0
    
    async def test_get_project(self, client: AsyncClient, auth_headers):
        """Test getting a project."""
        # Create a project first
        project_data = {
            "name": "Test Project",
            "description": "A test project"
        }
        create_response = await client.post(
            "/api/v1/projects",
            json=project_data,
            headers=auth_headers
        )
        project_id = create_response.json()["id"]
        
        # Get the project
        response = await client.get(
            f"/api/v1/projects/{project_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == project_id
        assert data["name"] == project_data["name"]
