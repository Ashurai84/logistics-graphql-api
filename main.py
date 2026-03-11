import sqlite3
import typing
from datetime import datetime
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
import strawberry
from strawberry.fastapi import GraphQLRouter

def get_db_connection():
    conn = sqlite3.connect('logistics.db')
    conn.row_factory = sqlite3.Row
    return conn

@strawberry.type
class Driver:
    id: strawberry.ID
    name: str
    phone: str
    vehicleNumber: str
    availabilityStatus: str

@strawberry.type
class Warehouse:
    id: strawberry.ID
    name: str
    location: str

@strawberry.type
class TrackingUpdate:
    id: strawberry.ID
    shipmentId: strawberry.ID
    location: str
    timestamp: str
    status: str

@strawberry.type
class Assignment:
    id: strawberry.ID
    shipmentId: strawberry.ID
    driverId: strawberry.ID
    assignedDate: str

    @strawberry.field
    def driver(self) -> Driver:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers WHERE id = ?", (self.driverId,))
        row = cursor.fetchone()
        conn.close()
        return Driver(id=row['id'], name=row['name'], phone=row['phone'], vehicleNumber=row['vehicle_number'], availabilityStatus=row['availability_status'])

@strawberry.type
class Shipment:
    id: strawberry.ID
    senderName: str
    receiverName: str
    origin: str
    destination: str
    status: str

    @strawberry.field
    def trackingUpdates(self) -> typing.List[TrackingUpdate]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tracking_updates WHERE shipment_id = ? ORDER BY timestamp DESC", (self.id,))
        rows = cursor.fetchall()
        conn.close()
        return [TrackingUpdate(id=r['id'], shipmentId=r['shipment_id'], location=r['location'], timestamp=r['timestamp'], status=r['status']) for r in rows]

    @strawberry.field
    def assignment(self) -> typing.Optional[Assignment]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM assignments WHERE shipment_id = ?", (self.id,))
        r = cursor.fetchone()
        conn.close()
        if r:
            return Assignment(id=r['id'], shipmentId=r['shipment_id'], driverId=r['driver_id'], assignedDate=r['assigned_date'])
        return None

@strawberry.type
class Query:
    @strawberry.field
    def shipments(self) -> typing.List[Shipment]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM shipments")
        rows = cursor.fetchall()
        conn.close()
        return [Shipment(id=r['id'], senderName=r['sender_name'], receiverName=r['receiver_name'], origin=r['origin'], destination=r['destination'], status=r['status']) for r in rows]

    @strawberry.field
    def drivers(self) -> typing.List[Driver]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM drivers")
        rows = cursor.fetchall()
        conn.close()
        return [Driver(id=r['id'], name=r['name'], phone=r['phone'], vehicleNumber=r['vehicle_number'], availabilityStatus=r['availability_status']) for r in rows]

@strawberry.input
class AssignDriverInput:
    shipmentId: int
    driverId: int

@strawberry.type
class AssignDriverPayload:
    assignment: typing.Optional[Assignment]
    error: typing.Optional[str]

@strawberry.input
class AddTrackingUpdateInput:
    shipmentId: int
    location: str
    status: str

@strawberry.type
class AddTrackingUpdatePayload:
    trackingUpdate: typing.Optional[TrackingUpdate]
    error: typing.Optional[str]

@strawberry.type
class Mutation:
    @strawberry.mutation
    def assignDriver(self, input: AssignDriverInput) -> AssignDriverPayload:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 4. Assignment restrictions: Check if shipment already has a driver
        cursor.execute("SELECT id FROM assignments WHERE shipment_id = ?", (input.shipmentId,))
        if cursor.fetchone():
            conn.close()
            return AssignDriverPayload(assignment=None, error="Shipment already has an assigned driver.")
            
        # 2. Driver availability validation
        cursor.execute("SELECT availability_status FROM drivers WHERE id = ?", (input.driverId,))
        driver = cursor.fetchone()
        if not driver:
            conn.close()
            return AssignDriverPayload(assignment=None, error="Driver not found.")
            
        if driver['availability_status'] != 'available':
            conn.close()
            return AssignDriverPayload(assignment=None, error="Driver is not currently available.")
            
        # 3. Create assignment
        date_str = datetime.now().isoformat()
        cursor.execute("INSERT INTO assignments (shipment_id, driver_id, assigned_date) VALUES (?, ?, ?)", 
                       (input.shipmentId, input.driverId, date_str))
        assignment_id = cursor.lastrowid
        
        # Update driver status to busy and shipment status to in_transit
        cursor.execute("UPDATE drivers SET availability_status = 'busy' WHERE id = ?", (input.driverId,))
        cursor.execute("UPDATE shipments SET status = 'in_transit' WHERE id = ?", (input.shipmentId,))
        
        # 6. Shipment history maintained: Auto-insert a tracking update for assignment
        cursor.execute("INSERT INTO tracking_updates (shipment_id, location, timestamp, status) VALUES (?, ?, ?, ?)",
                       (input.shipmentId, 'Dispatch Center', date_str, 'in_transit'))
        
        conn.commit()
        conn.close()
        
        return AssignDriverPayload(
            assignment=Assignment(id=assignment_id, shipmentId=input.shipmentId, driverId=input.driverId, assignedDate=date_str),
            error=None
        )

    @strawberry.mutation
    def addTrackingUpdate(self, input: AddTrackingUpdateInput) -> AddTrackingUpdatePayload:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if shipment exists
        cursor.execute("SELECT id FROM shipments WHERE id = ?", (input.shipmentId,))
        if not cursor.fetchone():
            conn.close()
            return AddTrackingUpdatePayload(trackingUpdate=None, error="Shipment not found.")
            
        date_str = datetime.now().isoformat()
        # 3. Tracking update accuracy
        cursor.execute("INSERT INTO tracking_updates (shipment_id, location, timestamp, status) VALUES (?, ?, ?, ?)",
                       (input.shipmentId, input.location, date_str, input.status))
        update_id = cursor.lastrowid
        
        # 1. Shipment status transitions
        cursor.execute("UPDATE shipments SET status = ? WHERE id = ?", (input.status, input.shipmentId))
        
        # 5. Delivery confirmation
        if input.status == 'delivered':
            cursor.execute("SELECT driver_id FROM assignments WHERE shipment_id = ?", (input.shipmentId,))
            assignment = cursor.fetchone()
            if assignment:
                # Free up the driver
                cursor.execute("UPDATE drivers SET availability_status = 'available' WHERE id = ?", (assignment['driver_id'],))
        
        conn.commit()
        conn.close()
        
        return AddTrackingUpdatePayload(
            trackingUpdate=TrackingUpdate(id=update_id, shipmentId=input.shipmentId, location=input.location, timestamp=date_str, status=input.status),
            error=None
        )

schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema)

app = FastAPI(title="Logistics Delivery Tracking API", description="GraphQL API for College Practical Semester IV")
app.include_router(graphql_app, prefix="/graphql")

@app.get("/")
def read_root():
    return RedirectResponse(url="/graphql")
