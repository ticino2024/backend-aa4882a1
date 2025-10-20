"""Tests for task endpoints."""

import pytest
from httpx import AsyncClient


class TestTasks:
    """Test task endpoints."""
    
    async def test_create_task(self, client: AsyncClient, auth_headers):
        """Test task creation."""
        # Create a project first
        project_data = {
            "name": "Test Project",
            "description": "A test project"
        }
        project_response = await client.post(
            "/api/v1/projects",
            json=project_data,
            headers=auth_headers
        )
        project_id = project_response.json()["id"]
        
        # Create a task
        task_data = {
            "title": "Test Task",
            "description": "A test task",
            "project_id": project_id,
            "priority": "medium"
        }
        
        response = await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == task_data["title"]
        assert data["description"] == task_data["description"]
        assert data["project_id"] == project_id
        assert "id" in data
    
    async def test_list_tasks(self, client: AsyncClient, auth_headers):
        """Test listing tasks."""
        # Create a project and task first
        project_data = {"name": "Test Project"}
        project_response = await client.post(
            "/api/v1/projects",
            json=project_data,
            headers=auth_headers
        )
        project_id = project_response.json()["id"]
        
        task_data = {
            "title": "Test Task",
            "project_id": project_id
        }
        await client.post(
            "/api/v1/tasks",
            json=task_data,
            headers=auth_headers
        )
        
        # List tasks
        response = await client.get(
            f"/api/v1/tasks?project_id={project_id}",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "tasks" in data
        assert "total" in data
        assert len(data["tasks"]) > 0
