# Viva Q&A - Logistics Delivery Tracking System

### 1. What is GraphQL and how is it different from REST?
**Answer:** GraphQL is a query language for APIs and a runtime for fulfilling those queries with your existing data. Unlike REST, which exposes multiple endpoints for different resources (e.g., `/shipments`, `/drivers`), GraphQL exposes a single endpoint (e.g., `/graphql`). It allows the client to request exactly what they need—nothing more, nothing less. This eliminates problems like over-fetching or under-fetching of data.

### 2. What packages/technologies did we use here and why?
**Answer:** We used:
- **Python:** The core programming language.
- **FastAPI:** A modern, fast web framework for building APIs in Python. It's used to serve our HTTP routes and host the GraphQL server.
- **Strawberry (`strawberry-graphql`):** A Python library for creating GraphQL APIs using Python type hints (`@strawberry.type`). It is modern, type-safe, and integrates seamlessly with FastAPI.
- **SQLite3:** A lightweight, disk-based database. It requires no separate server setup, making it perfect for rapid prototyping and college practicals.

### 3. How did we implement "Shipment status transitions"?
**Answer:** In the `addTrackingUpdate` mutation, whenever a new tracking location/status is recorded, we immediately run an `UPDATE shipments SET status = ?` SQL command. This maps the parent shipment row to the latest status. This ensures the current shipment status is always synchronized with its last tracking update history.

### 4. How did we enforce "Assignment restrictions" (preventing multiple drivers per shipment)?
**Answer:** We implemented this in two layers:
1. **Database layer:** The `shipment_id` column in the `assignments` table acts as a `UNIQUE` constraint. 
2. **Application logic:** In the `assignDriver` mutation, we run a query: `SELECT id FROM assignments WHERE shipment_id = ?`. If an assignment already exists, the mutation aborts and returns a custom error: `"Shipment already has an assigned driver."`

### 5. How did we ensure "Driver availability validation"?
**Answer:** Before assigning a driver in the `assignDriver` mutation, the code queries the `drivers` table for the target driver. We check if `driver['availability_status'] == 'available'`. If they are marked `busy`, the API rejects the assignment. Once successfully assigned, the status flips to `busy`. 

### 6. Explain the concept of "Delivery Confirmation" in our code.
**Answer:** In the `addTrackingUpdate` mutation, we check if the incoming tracking update `status` equals `delivered`. If it does, our system acknowledges the delivery is complete. It looks up the currently assigned driver for that shipment via the `assignments` table, and automatically sets their `availability_status` back to `available`, freeing them up for future deliveries!

### 7. How are relations resolved in Strawberry GraphQL (e.g., fetching a Driver from an Assignment)?
**Answer:** Relations are resolved using resolver functions decorated with `@strawberry.field` inside our classes. For example, the `Assignment` type has a method `def driver(self) -> Driver:`. When a GraphQL query asks for the `driver` field within an `assignment`, this function executes behind the scenes safely, issues a `SELECT` query targeting `self.driverId` against the `drivers` table, and returns a concrete `Driver` object automatically.

### 8. What would you change or improve in this code for production?
**Answer:**
- **Database:** Migrate from SQLite to a robust relational database like PostgreSQL.
- **ORM:** Introduce an Object-Relational Mapper (ORM) like SQLAlchemy or Prisma to avoid writing raw SQL strings, preventing SQL Injection vulnerabilities and making complex queries easier.
- **Authentication/Authorization:** Add middleware to secure the `.assignDriver` endpoints so only authenticated administrators can execute those mutations.
- **DataLoader:** Implement GraphQL DataLoaders to solve the N+1 query problem, which currently happens when requesting relationships (like tracking updates for a large list of shipments simultaneously).
- **Date/Time Typing:** Map date strings directly onto Python `datetime` objects and Strawberry Date/DateTime scalars.

### 9. Give an example of how you can query all shipments and their nested tracking updates.
**Answer:**
```graphql
query {
  shipments {
    id
    senderName
    receiverName
    status
    trackingUpdates {
      location
      timestamp
      status
    }
  }
}
```

### 10. Give an example of a Mutation payload sent by a client to Assign a Driver.
**Answer:**
```graphql
mutation {
  assignDriver(input: {
    shipmentId: 1
    driverId: 2
  }) {
    assignment { 
      id 
      assignedDate
      driver {
        name
        vehicleNumber
      }
    }
    error
  }
}
```
This payload attempts to map Driver 2 to Shipment 1, returning their basic assignment details along with the nested Driver information.
