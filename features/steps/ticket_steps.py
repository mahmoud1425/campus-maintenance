from behave import given, then, when


def user_id(context, username):
    import db
    with context.app.app_context():
        return db.get_db().execute(
            "SELECT id FROM users WHERE username = ?", (username,)).fetchone()["id"]


def insert_ticket(context, title, status="Open", technician=None):
    import db
    reporter = user_id(context, "sara")
    technician_id = user_id(context, technician) if technician else None
    with context.app.app_context():
        database = db.get_db()
        cursor = database.execute(
            "INSERT INTO tickets (title, category, location, status, reporter_id, technician_id)"
            " VALUES (?, 'Electrical', 'Hall B', ?, ?, ?)",
            (title, status, reporter, technician_id))
        database.commit()
        context.tickets[title] = cursor.lastrowid


def ticket_row(context, title):
    import db
    with context.app.app_context():
        return db.get_db().execute(
            "SELECT t.status, u.username AS technician FROM tickets t"
            " LEFT JOIN users u ON u.id = t.technician_id WHERE t.id = ?",
            (context.tickets[title],)).fetchone()


@given('I am logged in as "{username}"')
def step_login(context, username):
    context.client.post("/login", data={"username": username})


@given('an open ticket "{title}" exists')
def step_open_ticket(context, title):
    insert_ticket(context, title)


@given('a ticket "{title}" is assigned to "{technician}" with status "{status}"')
def step_assigned_ticket(context, title, technician, status):
    insert_ticket(context, title, status=status, technician=technician)


@when('I report a ticket titled "{title}" in category "{category}" at location "{location}"')
def step_report(context, title, category, location):
    context.response = context.client.post("/tickets/new", data={
        "title": title, "category": category, "location": location, "description": ""},
        follow_redirects=True)


@when('I assign ticket "{title}" to "{technician}"')
def step_assign(context, title, technician):
    context.response = context.client.post(
        f"/tickets/{context.tickets[title]}/assign",
        data={"technician_id": user_id(context, technician)}, follow_redirects=True)


@when('I change ticket "{title}" to status "{status}"')
def step_change(context, title, status):
    context.response = context.client.post(
        f"/tickets/{context.tickets[title]}/status",
        data={"status": status}, follow_redirects=True)


@then('I see the message "{message}"')
def step_message(context, message):
    assert message in context.response.get_data(as_text=True)


@then('ticket "{title}" has status "{status}"')
def step_status(context, title, status):
    assert ticket_row(context, title)["status"] == status


@then('ticket "{title}" is assigned to "{technician}"')
def step_technician(context, title, technician):
    assert ticket_row(context, title)["technician"] == technician


@then('my ticket list shows "{title}"')
def step_list(context, title):
    page = context.client.get("/").get_data(as_text=True)
    assert title in page
