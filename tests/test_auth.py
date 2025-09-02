async def test_register_and_login(client):
    r = await client.post("/auth/register", json={"email": "a@a.com", "password": "secret123"})
    assert r.status_code == 201, r.text
    r = await client.post("/auth/login", json={"email": "a@a.com", "password": "secret123"})
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    assert token
