import pytest
from app import create_app


@pytest.fixture()
def client():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://",
                      "SECRET_KEY": "test"})
    return app.test_client()


def register_and_login(client, email="stu@x.com"):
    client.post("/register", data={"name": "Stu", "email": email, "password": "secret1"})
    return client.post("/login", data={"email": email, "password": "secret1"},
                       follow_redirects=True)


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_home_page(client):
    assert client.get("/").status_code == 200


def test_register_login_and_dashboard(client):
    resp = register_and_login(client)
    assert b"Courses available for feedback" in resp.data


def test_invalid_login(client):
    resp = client.post("/login", data={"email": "no@x.com", "password": "bad"})
    assert b"Invalid email or password" in resp.data


def test_submit_feedback_once(client):
    register_and_login(client)
    data = {"teaching": 5, "content": 4, "interaction": 5, "overall": 5, "comments": "Great"}
    assert b"Thank you" in client.post("/feedback/1", data=data, follow_redirects=True).data
    assert b"already submitted" in client.post("/feedback/1", data=data,
                                               follow_redirects=True).data


def test_rating_validation(client):
    register_and_login(client)
    resp = client.post("/feedback/1", data={"teaching": 9})
    assert b"rating from 1 to 5" in resp.data


def test_student_cannot_open_admin(client):
    register_and_login(client)
    resp = client.get("/admin", follow_redirects=True)
    assert b"not authorised" in resp.data


def test_admin_flow(client):
    client.post("/login", data={"email": "admin@college.edu", "password": "admin123"})
    assert client.get("/admin").status_code == 200
    client.post("/admin/courses", data={"name": "AI", "faculty": "Dr. X"})
    assert b"AI" in client.get("/admin/courses").data
    assert client.get("/admin/export").mimetype == "text/csv"
