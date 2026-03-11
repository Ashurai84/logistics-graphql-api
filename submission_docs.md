# Submission Document

## System Overview
This project implements a Logistics Delivery Tracking System API. It is a GraphQL-based backend designed using Python, FastAPI, Strawberry (for GraphQL), and SQLite. The system models a real-world logistics application that allows creating shipments, tracking their real-time locations, and assigning available drivers to deliveries while enforcing business validations.

## Database Design
The application uses an SQLite relational database (`logistics.db`) with the following entities and relationships:
*   **`shipments`**: Represents packages. 
    *   *Attributes:* `id`, `sender_name`, `receiver_name`, `origin`, `destination`, `status`.
*   **`drivers`**: Represents delivery personnel. 
    *   *Attributes:* `id`, `name`, `phone`, `vehicle_number`, `availability_status`.
*   **`tracking_updates`**: Logs location history with a Many-to-One relationship to `shipments`. 
    *   *Attributes:* `id`, `shipment_id`, `location`, `timestamp`, `status`.
*   **`assignments`**: Links one driver to one shipment. 
    *   *Attributes:* `id`, `shipment_id`, `driver_id`, `assigned_date`.
*   **`warehouses`**: Storage hubs. 
    *   *Attributes:* `id`, `name`, `location`.

## GraphQL Schema
The system's schema defines the following core elements:
*   **Types**: `Shipment`, `Driver`, `Warehouse`, `TrackingUpdate`, and `Assignment`.
*   **Queries**:
    *   `shipments`: Fetches all shipments with their tracking logs and driver assignments.
    *   `drivers`: Fetches the list of drivers and their availability.
*   **Mutations**:
    *   `assignDriver`: Assigns a driver to a shipment (requires `shipmentId`, `driverId`).
    *   `addTrackingUpdate`: Logs a location update and changes the shipment's status (requires `shipmentId`, `location`, `status`).

## Implementation
The API is fully functional and enforces several business logic validations and workflows:
*   **Driver Assignment Validations**: Prevents assigning a driver who is currently "busy", and prevents assigning a new driver if the shipment already has one.
*   **Workflow Triggers**: When a driver is successfully assigned, their status automatically changes to "busy" and the shipment's status changes to "in_transit".
*   **Delivery Workflow**: When a shipment tracking update marks it as "delivered", the assigned driver's status automatically reverts to "available", freeing them for new shipments.

## Test Execution
The functionality can be tested using the provided GraphiQL playground at `http://127.0.0.1:8000/graphql`.
Sample executions demonstrate:
1.  **Driver Assignment:** Successfully assigning an available driver to a new shipment.
2.  **Duplicate Assignment Prevention:** Attempting to doubly-assign a driver to a shipment throws the error `"Shipment already has an assigned driver"`.
3.  **Availability Validation:** Attempting to assign a busy driver to a shipment throws the error `"Driver is not currently available"`.
4.  **Tracking Update:** Adding an `"in_transit"` location update for an active shipment updates its logs in real-time.
5.  **Status Flow:** Successfully marking a shipment as `"delivered"`, which demonstrably sets the driver back to `"available"`.

## Documentation
The system is thoroughly documented via the `README.md` and `VIVA_QNA.md`. 
*   **System Flow:** Database Initialization (via `init_db.py`) → Starting the FastAPI server (`main.py`) → Executing GraphiQL operations to interact with the entities. 
*   **Assumptions Made:** The system assumes a driver handles one shipment at a time and automatically generates tracking timestamps server-side for all operations to maintain a single source of truth.
