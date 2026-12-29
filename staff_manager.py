
import json
import os

from staff import Staff


class StaffManager:

    def __init__(self):
        self.staff_members = []
        self.file_path = "data/staff.json"

        self.load_staff()

    def add_staff(self, staff):
        username = staff.username.strip().lower()

        for existing_staff in self.staff_members:
            if existing_staff.username.strip().lower() == username:
                return False

            if existing_staff.staff_id == staff.staff_id:
                return False

        if staff.role not in {"Manager", "Technician"}:
            return False

        self.staff_members.append(staff)
        self.save_staff()

        return True

    def view_staff(self):
        return self.staff_members

    def remove_staff(self, staff_id, current_staff_id):
        staff_to_remove = None

        for staff in self.staff_members:
            if staff.staff_id == staff_id:
                staff_to_remove = staff
                break

        if not staff_to_remove:
            return False

        # Prevent managers from removing their own account.
        if staff_to_remove.staff_id == current_staff_id:
            return False

        # Prevent removing the last remaining manager.
        if staff_to_remove.role == "Manager":
            manager_count = sum(
                1 for staff in self.staff_members
                if staff.role == "Manager"
            )

            if manager_count <= 1:
                return False

        self.staff_members.remove(staff_to_remove)
        self.save_staff()

        return True

    def change_staff_role(self, staff_id, new_role, current_staff_id):
        staff_to_update = None

        for staff in self.staff_members:
            if staff.staff_id == staff_id:
                staff_to_update = staff
                break

        if not staff_to_update:
            return False

        if new_role not in {"Manager", "Technician"}:
            return False

        # Prevent changing your own role.
        if staff_to_update.staff_id == current_staff_id:
            return False

        # Prevent demoting the last remaining manager.
        if staff_to_update.role == "Manager" and new_role == "Technician":
            manager_count = sum(
                1 for staff in self.staff_members
                if staff.role == "Manager"
            )

            if manager_count <= 1:
                return False

        staff_to_update.role = new_role
        self.save_staff()

        return True

    def authenticate(self, username, password):
        username = username.strip().lower()

        for staff in self.staff_members:
            if staff.username.strip().lower() == username:
                if staff.verify_password(password):
                    return staff

        return None

    def save_staff(self):
        os.makedirs("data", exist_ok=True)

        staff_data = []

        for staff in self.staff_members:
            staff_data.append({
                "staff_id": staff.staff_id,
                "name": staff.name,
                "username": staff.username,
                "role": staff.role,
                "salt": staff.salt,
                "password_hash": staff.password_hash
            })

        with open(self.file_path, "w") as file:
            json.dump(staff_data, file, indent=4)

    def load_staff(self):
        try:
            with open(self.file_path, "r") as file:
                staff_data = json.load(file)

            if not isinstance(staff_data, list):
                raise ValueError("Staff data must be a list.")

            self.staff_members = []

            for data in staff_data:
                staff = Staff(
                    staff_id=data["staff_id"],
                    name=data["name"],
                    username=data["username"],
                    role=data["role"],
                    salt=data["salt"],
                    password_hash=data["password_hash"]
                )

                self.staff_members.append(staff)

        except FileNotFoundError:
            self.staff_members = []

        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            self.staff_members = []
            print("Staff data file is invalid or corrupted.")
