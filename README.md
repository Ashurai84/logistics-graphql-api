# 🚚 Logistics Delivery Tracking System API

**Semester IV Case Study:** B.Tech CSE 2024-28 (GraphQL & Graph DB)

This is a complete, lightweight GraphQL API built with **Python**, **FastAPI**, **Strawberry**, and **SQLite**. It models a real-world logistics application that allows comprehensive tracking of shipments, dynamic driver assignments, and business logic validations.

## ✨ Features
*   **Driver Management**: Assign available drivers to new shipments.
*   **Real-time Tracking**: Update and log the location of shipments as they move from origin to destination.
*   **Business Logic Validation**: 
    *   Prevents assigning a driver who is already "busy".
    *   Prevents assigning multiple drivers to the same shipment.
*   **Automated Workflows**: 
    *   Assigning a driver automatically changes their status to "busy" and the shipment to "in_transit".
    *   Marking a shipment as "delivered" automatically frees up the assigned driver back to "available".

---

## 🛠️ How to Start the Project Locally

### 1. Initialize the Database
Before running the server, you need to create the database (`logistics.db`) and inject the initial dummy data. Open your terminal in the root folder and run:
```bash
python init_db.py
```
*Expected Output:* `Database initialized successfully with test data.`

### 2. Start the Server
Start the local FastAPI web server:
```bash
uvicorn main:app --reload
```
*Expected Output:* `Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)`

### 3. Open the GraphQL Playground
Open your browser and navigate to the built-in IDE to test queries and mutations:
**Local:** http://127.0.0.1:8000/graphql
**Live (Production):** [https://logistics-graphql-api.onrender.com/graphql](https://logistics-graphql-api.onrender.com/graphql)

---

## 🚀 Deployment (Render)

This API can be easily hosted on Render for free.
1. Push this code to a GitHub Repository.
2. Sign in to [Render](https://render.com/) and create a new **Web Service**.
3. Connect your repository.
4. Set the Environment to **Python 3**.
5. Set the Build Command to: 
   `pip install -r requirements.txt && python init_db.py`
6. Set the Start Command to: 
   `uvicorn main:app --host 0.0.0.0 --port $PORT`
7. Click **Create** and your API will be live!

---

## 🧪 Testing the API: Step-by-Step Guide
You can test the core capabilities of the system using these GraphQL operations in the Playground.

### Step 1: Initial State Check
See all current shipments and driver statuses.
```graphql
query ViewAll {
  shipments {
    id
    senderName
    receiverName
    status
  }
  drivers {
    id
    name
    availabilityStatus
  }
}
```

### Step 2: Assign a Driver (Success)
*Assigns Driver 1 to Shipment 1. Driver 1 will become 'busy'.*
```graphql
mutation SuccessfulAssignment {
  assignDriver(input: {
    shipmentId: 1
    driverId: 1
  }) {
    assignment {
      id
      assignedDate
      driver {
        name
        availabilityStatus 
      }
    }
    error
  }
}
```

### Step 3: Prevent Overbooking (Validation Test)
*Try assigning a new Driver (Driver 3) to the SAME Shipment 1. The API rejects this.*
```graphql
mutation PreventDoubleBooking {
  assignDriver(input: {
    shipmentId: 1
    driverId: 3
  }) {
    assignment { id }
    error 
  }
}
```

### Step 4: Add Real-Time Tracking Update
*Add a location update for Shipment 1.*
```graphql
mutation UpdateTracking {
  addTrackingUpdate(input: {
    shipmentId: 1
    location: "Sort Facility, Main Hub"
    status: "in_transit"
  }) {
    trackingUpdate {
      location
      timestamp
      status
    }
    error
  }
}
```

### Step 5: Full Shipment History
*View the shipment log, showing assignments and the tracking history.*
```graphql
query ViewFullHistory {
  shipments {
    id
    status
    assignment {
      driver {
        name
      }
    }
    trackingUpdates {
      location
      timestamp
      status
    }
  }
}
```

### Step 6: Delivery Confirmation (Automated Workflow)
*Mark Shipment 1 as "delivered". This will automatically trigger Driver 1 to become "available" again!*
```graphql
mutation ConfirmDelivery {
  addTrackingUpdate(input: {
    shipmentId: 1
    location: "Customer Front Porch"
    status: "delivered"
  }) {
    trackingUpdate {
      id
      status
    }
  }
}
```

---

## 📁 File Structure
- `init_db.py`: Connects to SQLite and creates the database tables. Populates them with `INSERT` statements to test the API easily.
- `main.py`: The actual web server script. Contains all the GraphQL Object Types (`@strawberry.type`), database read/write queries, and data validation rules.
- `requirements.txt`: The package dependencies needed to run the project.
- `submission_docs.md`: Specific theoretical deliverables and design overviews required for grading.
- `VIVA_QNA.md`: A Q&A document explaining how everything works underneath for Viva questioning.
