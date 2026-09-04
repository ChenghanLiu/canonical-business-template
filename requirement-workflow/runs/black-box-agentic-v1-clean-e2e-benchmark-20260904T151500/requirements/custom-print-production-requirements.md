# Business Purpose

- The application must provide a validated demo for a custom print shop to manage customer print orders from draft submission through proof approval, production, and completion.

# Actors And Access

- Customer can register, login, and view only the customer's own print orders.
- Designer can login, view submitted print orders, and upload a proof image or proof document for an assigned order.
- Production Manager can login, view all orders, and move approved orders through production to completion.
- Unauthorized Customer cannot view or approve another customer's print order.

# Order Workflow

- Customer can create a draft print order with title, product type, quantity, due date, artwork notes, and contact details.
- Customer can submit a draft order and the persisted order status must become SUBMITTED.
- Designer can assign the submitted order to the designer and publish a proof, changing the persisted status to PROOF_READY.
- Customer can approve the proof for the customer's own order, changing the persisted status to APPROVED.
- Customer can reject the proof with required feedback, changing the persisted status to CHANGES_REQUESTED so the designer can publish a revised proof.
- Production Manager can start production only for an APPROVED order, changing the persisted status to IN_PRODUCTION.
- Production Manager can complete an IN_PRODUCTION order, changing the persisted status to COMPLETED.
- The system must reject invalid workflow transitions and preserve the prior persisted status.

# Data And API

- The application must persist users, print orders, proof metadata, proof decisions, status history, and timestamps in a relational database across service restarts.
- The backend must expose authenticated APIs needed by the frontend for login, order creation, order listing, order detail, proof publication, proof approval or rejection, and production status transitions.

# User Interface

- The frontend must provide role-appropriate navigation, searchable order lists, order detail with visible status history, order creation, proof review, and production queue interactions.
- The frontend must show clear validation and authorization errors without silently changing order state.
- The UI must be responsive at desktop, tablet, and mobile widths, with no horizontal overflow and with primary workflow actions visible and usable.
- The visual design should suit a modern print-production workspace, distinguish workflow statuses clearly, and avoid a generic one-page CRUD layout.

# Demo Runtime

- The delivered demo must include documented synthetic accounts for Customer, Designer, and Production Manager and must not contain real credentials.
- The full-stack demo must run with Docker Compose, initialize its own database state, expose reachable backend and frontend services, and include concise startup and shutdown instructions.
