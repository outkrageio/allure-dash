import pytest


class TestProjects:
    """Tests for project CRUD operations."""

    def test_create_project(self, client):
        """Test creating a new project."""
        response = client.post(
            "/api/v1/projects",
            json={"name": "Test Project", "description": "A test project"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Project"
        assert data["slug"] == "test-project"
        assert data["description"] == "A test project"
        assert "id" in data
        assert "created_at" in data

    def test_create_project_without_description(self, client):
        """Test creating a project without description."""
        response = client.post(
            "/api/v1/projects",
            json={"name": "Simple Project"}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Simple Project"
        assert data["description"] is None

    def test_create_project_duplicate_name(self, client):
        """Test creating projects with duplicate names creates unique slugs."""
        # Create first project
        response1 = client.post(
            "/api/v1/projects",
            json={"name": "My Project"}
        )
        assert response1.status_code == 201

        # Create second project with same name
        response2 = client.post(
            "/api/v1/projects",
            json={"name": "My Project"}
        )
        assert response2.status_code == 201

        # Slugs should be different
        assert response1.json()["slug"] != response2.json()["slug"]

    def test_list_projects_empty(self, client):
        """Test listing projects when none exist."""
        response = client.get("/api/v1/projects")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_projects(self, client):
        """Test listing projects."""
        # Create some projects
        client.post("/api/v1/projects", json={"name": "Project 1"})
        client.post("/api/v1/projects", json={"name": "Project 2"})

        response = client.get("/api/v1/projects")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_project(self, client):
        """Test getting a single project."""
        # Create a project
        create_response = client.post(
            "/api/v1/projects",
            json={"name": "Get Me"}
        )
        project_id = create_response.json()["id"]

        # Get the project
        response = client.get(f"/api/v1/projects/{project_id}")
        assert response.status_code == 200
        assert response.json()["name"] == "Get Me"

    def test_get_project_not_found(self, client):
        """Test getting a non-existent project."""
        response = client.get("/api/v1/projects/9999")
        assert response.status_code == 404

    def test_update_project(self, client):
        """Test updating a project."""
        # Create a project
        create_response = client.post(
            "/api/v1/projects",
            json={"name": "Original Name"}
        )
        project_id = create_response.json()["id"]

        # Update the project
        response = client.put(
            f"/api/v1/projects/{project_id}",
            json={"name": "Updated Name", "description": "New description"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["description"] == "New description"

    def test_delete_project(self, client):
        """Test deleting a project."""
        # Create a project
        create_response = client.post(
            "/api/v1/projects",
            json={"name": "Delete Me"}
        )
        project_id = create_response.json()["id"]

        # Delete the project
        response = client.delete(f"/api/v1/projects/{project_id}")
        assert response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/v1/projects/{project_id}")
        assert get_response.status_code == 404

    def test_delete_project_not_found(self, client):
        """Test deleting a non-existent project."""
        response = client.delete("/api/v1/projects/9999")
        assert response.status_code == 404
