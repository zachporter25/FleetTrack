from datetime import datetime

class Maintenance:

    def __init__(self, aircraft_id, description, estimated_completion):
        self.aircraft_id = aircraft_id
        self.description = description
        self.status = "In Progress"
        self.started_at = datetime.now()
        self.record_id = None
        self.estimated_completion = estimated_completion
        self.completed_at = None
        self.authorized_by = None

    def complete_maintenance(self, authorized_by):
        self.status = "Completed"
        self.completed_at = datetime.now()
        self.authorized_by = authorized_by

    def __str__(self):
        if self.status == "Completed":
            return (f"Aircraft: {self.aircraft_id}\n"
                    f"Description: {self.description}\n"
                    f"Status: {self.status}\n"
                    f"Started: {self.started_at}\n"
                    f"Estimated completion: {self.estimated_completion}\n"
                    f"Completed: {self.completed_at}\n"
                    f"Authorizer: {self.authorized_by}")
        else:
            return (f"Aircraft: {self.aircraft_id}\n"
                    f"Description: {self.description}\n"
                    f"Status: {self.status}\n"
                    f"Started: {self.started_at}\n"
                    f"Estimated completion: {self.estimated_completion}\n"
                    f"Record ID: {self.record_id}")

