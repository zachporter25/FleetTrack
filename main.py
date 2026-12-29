
from aircraft import Aircraft
from fleet_manager import FleetManager
from maintenance import Maintenance
from datetime import datetime
from staff import Staff
from staff_manager import StaffManager
from getpass import getpass



fleet_manager = FleetManager()
fleet_manager.load_aircraft()
fleet_manager.load_maintenance_records()

staff_manager = StaffManager()



if not staff_manager.staff_members:
    staff_manager.add_staff(
        Staff("S001", "John Smith", "jsmith", "password123", "Manager")
    )

    staff_manager.add_staff(
        Staff("S002", "Jane Brown", "jbrown", "password456", "Technician")
    )



def nonempty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()

        if value:
            return value
        else:
            print("Please enter an input.")



def login():
    print("---STAFF LOGIN---")

    username = nonempty("Username: ")
    password = nonempty("Password: ")

    logged_in_staff = staff_manager.authenticate(username, password)

    if logged_in_staff:
        print(
            f"Welcome, {logged_in_staff.name}\n"
            f"Role: {logged_in_staff.role}\n"
        )

        return logged_in_staff

    print("\nInvalid username or password.")
    return None



def staff_management_menu(staff_manager, logged_in_staff):

    while True:
        print("\n--- STAFF MANAGEMENT ---")
        print("1. Add Staff")
        print("2. View Staff")
        print("3. Remove Staff")
        print("4. Change Staff Role")
        print("5. Return to Main Menu")

        option = input("\nSelect an option: ").strip()

        match option:

            case "1":
                print("\n--- ADD STAFF ---")

                staff_id = nonempty("Enter staff ID: ").upper()
                name = nonempty("Enter staff name: ")
                username = nonempty("Enter username: ")
                password = getpass("Enter password: ")

                role = nonempty(
                    "Enter role (Manager/Technician): "
                ).title()

                if not password:
                    print("\nPassword cannot be empty.")
                    continue

                new_staff = Staff(
                    staff_id,
                    name,
                    username,
                    password,
                    role
                )

                if staff_manager.add_staff(new_staff):
                    print("\nStaff account successfully created!")
                else:
                    print(
                        "\nUnable to create account. "
                        "Check the staff ID, username, and role."
                    )

            case "2":
                print("\n--- STAFF MEMBERS ---")

                staff_members = staff_manager.view_staff()

                if not staff_members:
                    print("\nNo staff members found.")
                else:
                    for staff in staff_members:
                        print()
                        print(staff)

            case "3":
                print("\n--- REMOVE STAFF ---")

                staff_id = nonempty(
                    "Enter the staff ID to remove: "
                ).upper()

                if staff_manager.remove_staff(
                    staff_id,
                    logged_in_staff.staff_id
                ):
                    print("\nStaff account successfully removed!")
                else:
                    print(
                        "\nUnable to remove staff account. "
                        "Check the staff ID and manager restrictions."
                    )

            case "4":
                print("\n--- CHANGE STAFF ROLE ---")

                staff_id = nonempty(
                    "Enter the staff ID: "
                ).upper()

                new_role = nonempty(
                    "Enter new role (Manager/Technician): "
                ).title()

                if staff_manager.change_staff_role(
                    staff_id,
                    new_role,
                    logged_in_staff.staff_id
                ):
                    print("\nStaff role successfully updated!")
                else:
                    print(
                        "\nUnable to change staff role. "
                        "Check the staff ID, role, and manager restrictions."
                    )

            case "5":
                break

            case _:
                print("\nInvalid option.")



def main():

    logged_in_staff = login()

    if not logged_in_staff:
        return


    if logged_in_staff.role == "Manager":

        menu = (
            "--- MANAGER MENU ---\n"
            "\n1. View Aircraft\n"
            "2. Add Aircraft\n"
            "3. Archive Aircraft\n"
            "4. View Fleet\n"
            "5. Record Maintenance Order\n"
            "6. Complete Maintenance Order\n"
            "7. Search Maintenance Records\n"
            "8. View Maintenance History\n"
            "9. View Archived Aircraft\n"
            "10. Restore Archived Aircraft\n"
            "11. Staff Management\n"
            "12. Exit"
        )

    elif logged_in_staff.role == "Technician":

        menu = (
            "--- TECHNICIAN MENU ---\n"
            "\n1. View Aircraft\n"
            "2. View Fleet\n"
            "3. Record Maintenance Order\n"
            "4. Complete Maintenance Order\n"
            "5. Search Maintenance Records\n"
            "6. View Maintenance History\n"
            "7. Exit"
        )

    else:
        print("Unauthorized role.")
        return

    print("AIRCRAFT MAINTENANCE SYSTEM\n")
    print("Welcome to fleet management system!")

    while True:

        print(menu)


        while True:
            option = input("\nSelect an option: ").strip()

            try:
                if logged_in_staff.role == "Technician":

                    technician_options = {
                        1: "1",
                        2: "4",
                        3: "5",
                        4: "6",
                        5: "7",
                        6: "8",
                        7: "12"
                    }

                    option = int(option)

                    if option not in technician_options:
                        print("\nInvalid option")
                        continue

                    option = technician_options[option]

                else:
                    if not option.isdigit() or not 1 <= int(option) <= 12:
                        print("\nInvalid option")
                        continue

                break

            except ValueError:
                print("\nInvalid option")

        match option:


            case "1":
                requested_id = nonempty(
                    "\nEnter Aircraft ID: "
                ).upper()

                found_aircraft = fleet_manager.find_aircraft(requested_id)

                if found_aircraft:
                    print(f"Aircraft found: {found_aircraft}")
                else:
                    print("Aircraft ID not found. Please try again.")


            case "2":
                while True:
                    aircraft_id = nonempty(
                        "\nEnter new aircraft ID: "
                    ).upper()

                    if " " in aircraft_id:
                        print("Aircraft ID cannot contain spaces.")
                        continue

                    break

                model = nonempty(
                    "\nEnter aircraft model: "
                ).strip()

                new_aircraft = Aircraft(
                    aircraft_id,
                    model,
                    "Available"
                )

                if fleet_manager.add_aircraft(new_aircraft):
                    print("Aircraft successfully added!")
                else:
                    print("An aircraft with that ID already exists.")


            case "3":
                aircraft_id = nonempty(
                    "\nEnter aircraft ID to archive: "
                ).strip().upper()

                archived = fleet_manager.remove_aircraft(aircraft_id)

                if archived:
                    print("Aircraft successfully archived!")
                else:
                    print(
                        "Aircraft not found or has active "
                        "maintenance orders."
                    )


            case "4":
                aircraft_fleet = fleet_manager.view_all_aircraft()

                if not aircraft_fleet:
                    print("No aircraft found.")
                else:
                    print("----Active Fleet----")

                    for aircraft in aircraft_fleet:
                        print(aircraft)


            case "5":
                aircraft_id = nonempty(
                    "\nEnter aircraft ID: "
                ).strip().upper()

                found = fleet_manager.find_aircraft(aircraft_id)

                if not found:
                    print("Aircraft ID not found. Please try again.")

                elif found.status == "Archived":
                    print(
                        "Cannot record maintenance for an archived aircraft."
                    )

                else:
                    print(f"Aircraft found: {found}")

                    description = nonempty(
                        "\nEnter maintenance description: "
                    ).strip()

                    while True:
                        estimated_completion = nonempty(
                            "\nEnter estimated completion (DD-MM-YYYY): "
                        )

                        estimated_completion = (
                            estimated_completion
                            .replace("/", "-")
                            .replace(".", "-")
                        )

                        try:
                            date_object = datetime.strptime(
                                estimated_completion,
                                "%d-%m-%Y"
                            )

                            estimated_completion = date_object.strftime(
                                "%Y-%m-%d"
                            )

                            break

                        except ValueError:
                            print(
                                "Invalid date. Please use DD-MM-YYYY."
                            )

                    record = Maintenance(
                        aircraft_id,
                        description,
                        estimated_completion
                    )

                    if fleet_manager.add_maintenance_record(record):
                        print("Maintenance record successfully added!")
                        print(f"Record ID: {record.record_id}")
                    else:
                        print(
                            "Unable to add maintenance record. "
                            "The aircraft may be archived or unavailable."
                        )


            case "6":
                record_id = nonempty("Enter Record ID: ")

                completed = fleet_manager.complete_record(
                    record_id,
                    logged_in_staff.staff_id
                )

                if completed:
                    print("Record successfully completed!")
                else:
                    print(
                        "Maintenance record not found or already completed."
                    )


            case "7":
                record_id = nonempty("Enter Record ID: ")

                found = fleet_manager.search_record(record_id)

                if found:
                    print(found)
                else:
                    print("Record ID not found. Please try again.")


            case "8":
                aircraft_id = nonempty(
                    "\nEnter aircraft ID: "
                ).strip().upper()

                found = fleet_manager.find_aircraft(aircraft_id)

                if not found:
                    print("Aircraft ID not found. Please try again.")

                else:
                    print(f"Aircraft found: {found}")

                    maintenance_history = (
                        fleet_manager.view_maintenance_history(aircraft_id)
                    )

                    if not maintenance_history:
                        print("No maintenance history found.")
                    else:
                        for record in maintenance_history:
                            print(record)


            case "9":
                archived_fleet = fleet_manager.view_archived_aircraft()

                if not archived_fleet:
                    print("There is no archived aircraft.")
                else:
                    print("----Archived Fleet----")

                    for aircraft in archived_fleet:
                        print(aircraft)


            case "10":
                aircraft_id = nonempty(
                    "\nEnter aircraft ID you wish to restore: "
                ).strip().upper()

                restored = fleet_manager.restore_aircraft(aircraft_id)

                if restored:
                    print("Aircraft restored successfully!")
                else:
                    print(
                        "Aircraft restoration failed. Please try again."
                    )


            case "11":
                if logged_in_staff.role == "Manager":
                    staff_management_menu(
                        staff_manager,
                        logged_in_staff
                    )


            case "12":
                print(
                    "Thank you for using Aircraft Management System!"
                )
                break


if __name__ == "__main__":
    try:
        main()

    except (KeyboardInterrupt, EOFError):
        print("\n\nThank you for using Aircraft Management System!")
