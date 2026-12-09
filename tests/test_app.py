from conftest import login


def create_ticket(client, title="Broken light", category="Electrical", location="Hall B"):
    return client.post("/tickets/new", data={
        "title": title, "category": category, "location": location,
        "description": "Flickers all day"}, follow_redirects=True)


def test_health(client):
    assert client.get("/health").get_json() == {"status": "ok"}


def test_login_required(client):
    response = client.get("/")
    assert response.status_code == 302 and "/login" in response.headers["Location"]


def test_unknown_user_cannot_log_in(client):
    response = login(client, "nobody")
    assert b"Unknown user" in response.data


def test_logout(client):
    login(client, "sara")
    client.get("/logout")
    assert client.get("/").status_code == 302


def test_reporter_creates_ticket(client):
    login(client, "sara")
    response = create_ticket(client)
    assert b"Ticket created." in response.data
    assert b"Broken light" in client.get("/").data


def test_invalid_ticket_is_rejected(client):
    login(client, "sara")
    response = create_ticket(client, title="Hi")
    assert response.status_code == 400
    assert b"at least 5 characters" in response.data


def test_only_reporter_can_create_ticket(client):
    login(client, "admin")
    assert client.get("/tickets/new").status_code == 403


def test_new_ticket_form_loads(client):
    login(client, "sara")
    assert client.get("/tickets/new").status_code == 200


def test_reporter_cannot_see_other_reporters_ticket(client):
    login(client, "sara")
    create_ticket(client)
    client.get("/logout")
    login(client, "omar")
    assert client.get("/tickets/1").status_code == 403
    assert b"Broken light" not in client.get("/").data


def test_missing_ticket_is_404(client):
    login(client, "admin")
    assert client.get("/tickets/999").status_code == 404


def assign(client, technician_id):
    return client.post("/tickets/1/assign", data={"technician_id": technician_id},
                       follow_redirects=True)


def test_admin_assigns_ticket(client):
    login(client, "sara")
    create_ticket(client)
    client.get("/logout")
    login(client, "admin")
    assert b"Assign to" in client.get("/tickets/1").data
    response = assign(client, 3)
    assert b"assigned to tech_ali" in response.data
    assert b"Assigned" in response.data


def test_ticket_cannot_be_assigned_twice(client):
    login(client, "sara")
    create_ticket(client)
    client.get("/logout")
    login(client, "admin")
    assign(client, 3)
    response = assign(client, 4)
    assert b"Only Open tickets can be assigned" in response.data


def test_cannot_assign_to_non_technician(client):
    login(client, "sara")
    create_ticket(client)
    client.get("/logout")
    login(client, "admin")
    assert b"only be assigned to a technician" in assign(client, 1).data


def test_assign_without_choice(client):
    login(client, "sara")
    create_ticket(client)
    client.get("/logout")
    login(client, "admin")
    response = client.post("/tickets/1/assign", data={}, follow_redirects=True)
    assert b"choose a technician" in response.data


def prepare_assigned(client):
    login(client, "sara")
    create_ticket(client)
    client.get("/logout")
    login(client, "admin")
    assign(client, 3)
    client.get("/logout")


def set_status(client, status):
    return client.post("/tickets/1/status", data={"status": status}, follow_redirects=True)


def test_technician_walks_ticket_to_closed(client):
    prepare_assigned(client)
    login(client, "tech_ali")
    assert b"Move to" in client.get("/tickets/1").data
    for status in ("In Progress", "Resolved", "Closed"):
        assert f"Status changed to {status}".encode() in set_status(client, status).data
    assert b"Move to" not in client.get("/tickets/1").data


def test_technician_cannot_skip_status(client):
    prepare_assigned(client)
    login(client, "tech_ali")
    assert b"cannot jump" in set_status(client, "Resolved").data


def test_other_technician_cannot_change_status(client):
    prepare_assigned(client)
    login(client, "tech_mona")
    assert b"assigned technician" in set_status(client, "In Progress").data
    assert client.get("/tickets/1").status_code == 403
    login(client, "tech_ali")
    assert b"Assigned" in client.get("/tickets/1").data


def test_technician_sees_only_own_tickets(client):
    prepare_assigned(client)
    login(client, "tech_mona")
    assert b"Broken light" not in client.get("/").data
