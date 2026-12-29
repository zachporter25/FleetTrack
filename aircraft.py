class Aircraft:

    def __init__(self, aircraft_id, model, status):
        self.id = aircraft_id
        self.model = model
        self.status = status


    def __str__(self):
        return f"Aircraft ID: {self.id} | Model: {self.model}  | Status: {self.status}"

