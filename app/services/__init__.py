"""Service layer: all business logic and database access lives here.

Routers stay thin and call into these functions, which keeps the application
testable and free of the SQL-in-the-view-layer pattern of the original scripts.
"""
