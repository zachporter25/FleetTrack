from fleet_manager import FleetManager

print("Starting test...")

fleet = FleetManager()

print("Loading aircraft...")

fleet.load_aircraft()

print("Aircraft loaded:", len(fleet.aircraft_fleet))

print("Fleet contents:")
for aircraft in fleet.view_all_aircraft():
    print(aircraft)

print("Test complete.")