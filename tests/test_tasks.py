async def auth_header(client):
    await client.post("/auth/register", json={"email": "b@b.com", "password": "secret123"})
    r = await client.post("/auth/login", json={"email": "b@b.com", "password": "secret123"})
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

async def test_crud_tasks(client):
    headers = await auth_header(client)
    r = await client.post("/tasks", json={"title": "Primera"}, headers=headers)
    assert r.status_code == 201, r.text
    task_id = r.json()["id"]

    r = await client.get("/tasks", headers=headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
    assert len(r.json()) >= 1

    r = await client.get(f"/tasks/{task_id}", headers=headers)
    assert r.status_code == 200
    assert r.json()["title"] == "Primera"

    r = await client.put(f"/tasks/{task_id}", json={"status": "completed"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["status"] == "completed"

    r = await client.delete(f"/tasks/{task_id}", headers=headers)
    assert r.status_code == 204

    r = await client.get(f"/tasks/{task_id}", headers=headers)
    assert r.status_code == 404
