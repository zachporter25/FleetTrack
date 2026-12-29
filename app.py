
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    g
)

from functools import wraps
from datetime import datetime

from aircraft import Aircraft
from maintenance import Maintenance
from fleet_manager import FleetManager
from staff_manager import StaffManager
from staff import Staff

app = Flask(__name__)
app.secret_key = "fleettrack-local-development-key"

fleet_manager = FleetManager()
fleet_manager.load_aircraft()
fleet_manager.load_maintenance_records()

staff_manager = StaffManager()


def login_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        staff_id = session.get("staff_id")

        if not staff_id:
            return redirect(url_for("login"))

        staff = next(
            (
                member for member in staff_manager.staff_members
                if member.staff_id == staff_id
            ),
            None
        )

        if not staff:
            session.clear()
            return redirect(url_for("login"))

        g.staff = staff

        return function(*args, **kwargs)

    return wrapper


def manager_required(function):
    @wraps(function)
    @login_required
    def wrapper(*args, **kwargs):
        if g.staff.role != "Manager":
            flash("You do not have permission to access this feature.", "danger")
            return redirect(url_for("home"))

        return function(*args, **kwargs)

    return wrapper


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        staff = staff_manager.authenticate(username, password)

        if staff:
            session.clear()
            session["staff_id"] = staff.staff_id
            return redirect(url_for("home"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))



@app.route("/")
@login_required
def home():
    aircraft = fleet_manager.view_all_aircraft()

    total_aircraft = len(aircraft)

    available_aircraft = sum(
        1 for a in aircraft
        if a.status == "Available"
    )

    aircraft_in_maintenance = sum(
        1 for a in aircraft
        if a.status == "In Maintenance"
    )

    recent_records = sorted(
        fleet_manager.maintenance_records,
        key=lambda record: record.started_at,
        reverse=True
    )[:5]

    return render_template(
        "dashboard.html",
        total_aircraft=total_aircraft,
        available_aircraft=available_aircraft,
        aircraft_in_maintenance=aircraft_in_maintenance,
        aircraft=aircraft,
        recent_records=recent_records
    )



@app.route("/aircraft")
@login_required
def aircraft_page():
    aircraft = fleet_manager.view_all_aircraft()

    return render_template(
        "aircraft.html",
        aircraft=aircraft
    )


@app.route("/aircraft/add", methods=["POST"])
@manager_required
def add_aircraft():
    aircraft_id = request.form.get(
        "aircraft_id", ""
    ).strip().upper()

    model = request.form.get(
        "model", ""
    ).strip()

    if not aircraft_id or not model:
        flash("Please complete all fields.", "danger")
        return redirect(url_for("aircraft_page"))

    if any(char.isspace() for char in aircraft_id):
        flash("Aircraft ID cannot contain spaces.", "danger")
        return redirect(url_for("aircraft_page"))

    new_aircraft = Aircraft(
        aircraft_id,
        model,
        "Available"
    )

    if fleet_manager.add_aircraft(new_aircraft):
        flash("Aircraft successfully added!", "success")
    else:
        flash("Aircraft ID already exists.", "danger")

    return redirect(url_for("aircraft_page"))


@app.route(
    "/aircraft/archive/<aircraft_id>",
    methods=["POST"]
)
@manager_required
def archive_aircraft(aircraft_id):
    if fleet_manager.remove_aircraft(aircraft_id):
        flash("Aircraft successfully archived.", "success")
    else:
        flash(
            "Unable to archive aircraft. It may have active maintenance records.",
            "danger"
        )

    return redirect(url_for("aircraft_page"))


@app.route("/archived")
@manager_required
def archived_page():
    aircraft = fleet_manager.view_archived_aircraft()

    return render_template(
        "archived.html",
        aircraft=aircraft
    )


@app.route(
    "/aircraft/restore/<aircraft_id>",
    methods=["POST"]
)
@manager_required
def restore_aircraft(aircraft_id):
    if fleet_manager.restore_aircraft(aircraft_id):
        flash("Aircraft successfully restored.", "success")
    else:
        flash("Unable to restore aircraft.", "danger")

    return redirect(url_for("archived_page"))




@app.route("/maintenance")
@login_required
def maintenance_page():
    aircraft = fleet_manager.view_all_aircraft()
    records = fleet_manager.maintenance_records

    aircraft_id = request.args.get("aircraft_id", "").strip().upper()
    sort_by = request.args.get("sort_by", "date")
    order = request.args.get("order", "desc")

    if aircraft_id:
        records = [
            record for record in records
            if record.aircraft_id.upper() == aircraft_id
        ]

    sort_options = {
        "record_id": lambda record: record.record_id or "",
        "aircraft_id": lambda record: record.aircraft_id,
        "date": lambda record: record.started_at,
        "estimated_completion": lambda record: record.estimated_completion,
        "status": lambda record: record.status
    }

    if sort_by not in sort_options:
        sort_by = "date"

    records = sorted(
        records,
        key=sort_options[sort_by],
        reverse=(order == "desc")
    )

    return render_template(
        "maintenance.html",
        aircraft=aircraft,
        records=records,
        sort_by=sort_by,
        order=order
    )




@app.route("/maintenance/add", methods=["POST"])
@login_required
def add_maintenance():
    aircraft_id = request.form.get(
        "aircraft_id", ""
    ).strip().upper()

    description = request.form.get(
        "description", ""
    ).strip()

    estimated_completion = request.form.get(
        "estimated_completion", ""
    ).strip()

    if not aircraft_id or not description or not estimated_completion:
        flash("Please complete all fields.", "danger")
        return redirect(url_for("maintenance_page"))

    aircraft = fleet_manager.find_aircraft(aircraft_id)

    if not aircraft or aircraft.status == "Archived":
        flash("Aircraft not found or archived.", "danger")
        return redirect(url_for("maintenance_page"))

    try:
        estimated_completion = datetime.strptime(
            estimated_completion,
            "%Y-%m-%d"
        ).strftime("%Y-%m-%d")

    except ValueError:
        flash("Invalid completion date.", "danger")
        return redirect(url_for("maintenance_page"))

    new_record = Maintenance(
        aircraft_id,
        description,
        estimated_completion
    )

    if fleet_manager.add_maintenance_record(new_record):
        flash("Maintenance successfully recorded!", "success")
    else:
        flash("Unable to record maintenance.", "danger")

    return redirect(url_for("maintenance_page"))


@app.route(
    "/maintenance/complete/<record_id>",
    methods=["POST"]
)
@login_required
def complete_maintenance(record_id):
    authorized_staff = g.staff

    if fleet_manager.complete_record(
        record_id,
        authorized_staff.staff_id
    ):
        flash("Maintenance successfully completed!", "success")
    else:
        flash(
            "Record not found or already completed.",
            "danger"
        )

    return redirect(url_for("maintenance_page"))


@app.route("/staff")
@manager_required
def staff_page():
    staff_members = staff_manager.view_staff()

    return render_template(
        "staff.html",
        staff_members=staff_members
    )


@app.route("/staff/add", methods=["POST"])
@manager_required
def add_staff():
    staff_id = request.form.get("staff_id", "").strip().upper()
    name = request.form.get("name", "").strip()
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    role = request.form.get("role", "").strip()

    if not all([staff_id, name, username, password, role]):
        flash("Please complete all fields.", "danger")
        return redirect(url_for("staff_page"))

    try:
        new_staff = Staff(
            staff_id,
            name,
            username,
            password,
            role
        )

        if staff_manager.add_staff(new_staff):
            flash("Staff member successfully added!", "success")
        else:
            flash("Unable to add staff member. Check for duplicate IDs or usernames.", "danger")

    except ValueError as error:
        flash(str(error), "danger")

    return redirect(url_for("staff_page"))


@app.route("/staff/remove/<staff_id>", methods=["POST"])
@manager_required
def remove_staff(staff_id):
    if staff_manager.remove_staff(staff_id, g.staff.staff_id):
        flash("Staff member successfully removed.", "success")
    else:
        flash("Unable to remove staff member.", "danger")

    return redirect(url_for("staff_page"))


@app.route("/staff/change-role/<staff_id>", methods=["POST"])
@manager_required
def change_staff_role(staff_id):
    role = request.form.get("role", "").strip()

    if role not in ["Manager", "Technician"]:
        flash("Invalid staff role.", "danger")
        return redirect(url_for("staff_page"))

    if staff_manager.change_staff_role(
        staff_id,
        role,
        g.staff.staff_id
    ):
        flash("Staff role successfully updated.", "success")
    else:
        flash("Unable to change staff role.", "danger")

    return redirect(url_for("staff_page"))


if __name__ == "__main__":
    app.run(debug=True)
