import json
from aircraft import Aircraft
from datetime import datetime
from maintenance import Maintenance
import os

class FleetManager:

    def __init__(self):
        self.aircraft_fleet = []
        self.maintenance_records = []
        self.record_id = 1

    def add_aircraft(self, aircraft):
            if self.find_aircraft(aircraft.id):
                return False

            self.aircraft_fleet.append(aircraft)
            self.save_aircraft()
            return True

    def find_aircraft(self, aircraft_id):
            aircraft_id = aircraft_id.strip().upper()

            for aircraft in self.aircraft_fleet:
                if aircraft.id.strip().upper() == aircraft_id:
                    return aircraft

            return None

    def view_all_aircraft(self):
        return [
            aircraft for aircraft in self.aircraft_fleet
            if aircraft.status != "Archived"
        ]

    def view_archived_aircraft(self):
        return [
            aircraft for aircraft in self.aircraft_fleet
            if aircraft.status == "Archived"
        ]
    def restore_aircraft(self, aircraft_id):
        def restore_aircraft(self, aircraft_id):
            aircraft = self.find_aircraft(aircraft_id)

            if not aircraft or aircraft.status != "Archived":
                return False

            aircraft.status = "Available"
            self.save_aircraft()
            return True

    def remove_aircraft(self, aircraft_id):
        aircraft_to_remove = self.find_aircraft(aircraft_id)

        if not aircraft_to_remove:
            return False

        active_records = any(
            record.aircraft_id == aircraft_id
            and record.status == "In Progress"
            for record in self.maintenance_records
        )

        if active_records:
            return False

        aircraft_to_remove.status = "Archived"
        self.save_aircraft()
        return True

    def add_maintenance_record(self, record):
        aircraft = self.find_aircraft(record.aircraft_id)

        if not aircraft or aircraft.status == "Archived":
            return False

        record.record_id = str(self.record_id).zfill(6)
        self.record_id += 1

        self.maintenance_records.append(record)
        aircraft.status = "In Maintenance"

        self.save_maintenance_records()
        self.save_aircraft()

        return True

    def update_aircraft_status(self, aircraft_id, new_status):
        allowed_statuses = {"Available", "In Maintenance", "Archived"}

        aircraft = self.find_aircraft(aircraft_id)

        if not aircraft or aircraft.status == "Archived":
            return False

        if new_status not in allowed_statuses:
            return False

        active_records = any(
            record.aircraft_id.strip().upper() == aircraft.id.strip().upper()
            and record.status == "In Progress"
            for record in self.maintenance_records
        )

        if new_status == "Available" and active_records:
            return False

        aircraft.status = new_status
        self.save_aircraft()

        return True

    def view_maintenance_history(self, aircraft_id):
        aircraft_id = aircraft_id.strip().upper()

        history = []

        for record in self.maintenance_records:
            if record.aircraft_id.strip().upper() == aircraft_id:
                history.append(record)

        return history

    def complete_record(self, record_id, authorised_by):
        record = self.search_record(record_id)

        if not record:
            return False

        if record.status == "Completed":
            return False

        record.complete_maintenance(authorised_by)
        aircraft = self.find_aircraft(record.aircraft_id)

        if aircraft:
            other_active_records = any(
                r.aircraft_id == record.aircraft_id
                and r.status == "In Progress"
                for r in self.maintenance_records
            )

            if not other_active_records:
                aircraft.status = "Available"

        self.save_maintenance_records()
        self.save_aircraft()
        return True

    def search_record(self, record_id):
        record_id = str(record_id).strip()

        for record in self.maintenance_records:
            if str(record.record_id).strip() == record_id:
                return record

        return None

    def load_aircraft(self):
        try:
            with open("data/aircraft.json", "r") as f:
                aircraft_data = json.load(f)

            self.aircraft_fleet = []

            for record in aircraft_data:
                aircraft = Aircraft(**record)
                self.aircraft_fleet.append(aircraft)

        except FileNotFoundError:
            self.aircraft_fleet = []
            print("No previous aircraft records found.")

        except json.JSONDecodeError:
            self.aircraft_fleet = []
            print("Aircraft data file is empty or invalid.")

    def save_aircraft(self):
        os.makedirs("data", exist_ok=True)

        aircraft_data = []

        for aircraft in self.aircraft_fleet:
            aircraft_data.append({
                "aircraft_id": aircraft.id,
                "model": aircraft.model,
                "status": aircraft.status
            })

        with open("data/aircraft.json", "w") as f:
            json.dump(aircraft_data, f, indent=4)

    def save_maintenance_records(self):

        os.makedirs("data", exist_ok=True)

        records_data = []

        for record in self.maintenance_records:
            records_data.append({
                "record_id": record.record_id,
                "aircraft_id": record.aircraft_id,
                "status": record.status,
                "description": record.description,
                "started_at": record.started_at.isoformat(),
                "estimated_completion": record.estimated_completion,
                "completed_at": (
                    record.completed_at.isoformat()
                    if record.completed_at else None
                ),
                "authorized_by": record.authorized_by,
            })

        with open("data/maintenance.json", "w") as f:
            json.dump(records_data, f, indent=4)

    def load_maintenance_records(self):
        try:
            with open("data/maintenance.json", "r") as f:
                records_data = json.load(f)

            self.maintenance_records = []

            for data in records_data:
                record = Maintenance(
                    aircraft_id=data["aircraft_id"],
                    description=data["description"],
                    estimated_completion=data["estimated_completion"]
                )

                record.record_id = data["record_id"]
                record.status = data["status"]
                record.started_at = datetime.fromisoformat(data["started_at"])

                if data["completed_at"]:
                    record.completed_at = datetime.fromisoformat(data["completed_at"])

                record.authorized_by = data["authorized_by"]

                self.maintenance_records.append(record)

            if self.maintenance_records:
                self.record_id = max(
                    int(record.record_id)
                    for record in self.maintenance_records
                ) + 1
            else:
                self.record_id = 1

        except FileNotFoundError:
            self.maintenance_records = []
            self.record_id = 1
            print("No previous maintenance records found.")

        except json.JSONDecodeError:
            self.maintenance_records = []
            self.record_id = 1
            print("Maintenance records file is empty or invalid.")
