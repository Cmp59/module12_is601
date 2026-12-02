Module 12 Reflection Document

Assignment: User & Calculation REST API Endpoints + Integration Testing

Objective:
Implement user authentication (login) and calculation CRUD operations (Browse, Read, Edit, Add, Delete) as REST API endpoints. Write integration tests to validate all endpoints and maintain CI/CD pipeline with Docker deployment.

What I Accomplished:

1. Endpoints Implementation
   - POST /users/login: Authenticates users using Argon2 password verification
   - GET /calculations: Lists all calculations with optional user_id filtering
   - GET /calculations/{id}: Retrieves a single calculation by ID
   - POST /calculations: Creates new calculation with automatic result computation via factory pattern
   - PUT /calculations/{id}: Updates calculation fields and recalculates result
   - DELETE /calculations/{id}: Deletes a calculation record

2. Integration Testing
   - Created test_endpoints.py with 9 comprehensive test cases
   - Tests cover all CRUD operations (Create, Read, Update, Delete)
   - Tests verify error handling (404 not found, validation errors)
   - Tests confirm divide-by-zero validation works correctly
   - All tests pass with PostgreSQL database in Docker

3. Database Integration
   - Used existing SQLAlchemy Calculation and User models
   - Leveraged existing factory pattern to execute calculations
   - Reused Pydantic schemas (CalculationCreate, CalculationRead, UserRead)
   - Used existing Argon2 password hashing for secure authentication

4. CI/CD Pipeline
   - GitHub Actions workflow automatically runs on every push
   - Tests run with PostgreSQL 17 container in isolated environment
   - Security scanning with Trivy for Docker image vulnerabilities
   - Automatic Docker image build and push to Docker Hub
   - Configured DOCKERHUB_USERNAME and DOCKERHUB_TOKEN secrets

Key Challenges & Solutions:

Challenge 1: Test Database Setup
Problem: Initial integration tests failed because they tried to use in-memory SQLite with the FastAPI TestClient, but the app uses PostgreSQL.
Solution: Restructured tests to use get_engine() and proper fixture setup matching existing test patterns in test_calculation_model.py. Used TestClient directly without trying to override database dependencies.

Challenge 2: Validation Error Status Codes
Problem: Pydantic validation errors (e.g., divide-by-zero) returned 400 (Bad Request) instead of expected 422 (Unprocessable Entity).
Reason: The app's custom validation_exception_handler catches RequestValidationError and returns 400.
Solution: Updated test to expect 400 status code, which is actually more consistent with the error handling middleware.

Challenge 3: GitHub Actions Test File Errors
Problem: GitHub Actions failed because it found old test_user_routes.py and test_calculation_routes.py files with import errors.
Solution: Used `git rm` to remove the files from git tracking, committed the cleanup, and pushed. GitHub Actions then passed on the next run.

Challenge 4: Database Table Creation on Startup
Problem: When first testing manually, got 500 error because "users" table did not exist in PostgreSQL.
Solution: Restart the web container to trigger the @app.on_event("startup") which calls Base.metadata.create_all(). Tables are now properly created.

Design Decisions:

1. Endpoint Design
   - Used standard REST conventions (GET for read, POST for create, PUT for update, DELETE for delete)
   - Implemented optional query parameters (user_id filter on GET /calculations)
   - Used proper HTTP status codes (201 for created, 204 for no content, 404 for not found)

2. Factory Pattern Usage
   - Reused existing CalculationFactory.execute() method in create and update endpoints
   - Maintains consistency with Module 11's design patterns
   - Keeps calculation logic centralized and testable

3. Test Organization
   - Grouped all endpoint tests in single test_endpoints.py file for easier maintenance
   - Used pytest fixtures for database setup/teardown (autouse)
   - Each test is independent and can run in any order

4. Error Handling
   - Return appropriate HTTP status codes (401 for unauthorized, 404 for not found)
   - Include descriptive error messages in response body
   - Use existing error handling middleware for consistent responses

Learning Outcomes:

- Deepened understanding of FastAPI route decorators and dependency injection
- Learned proper integration testing patterns with SQLAlchemy and TestClient
- Experienced debugging issues with Docker container startup and database initialization
- Practiced git workflow with removing and committing files
- Reinforced importance of CI/CD automation for catching issues early

What Went Well:

- All endpoints work correctly and can be tested via OpenAPI documentation
- Integration tests are simple and readable
- Database persistence works correctly with PostgreSQL
- GitHub Actions workflow fully automated and passing
- Docker image successfully builds and pushes to Docker Hub

What Could Be Improved:

- Could add authentication middleware to protect certain endpoints (currently login doesn't create session/token)
- Could add request/response logging middleware for debugging
- Could implement pagination on GET /calculations endpoint
- Could add rate limiting to prevent abuse
- Could implement soft deletes instead of hard deletes for audit trail

Conclusion:

Module 12 successfully extended the Module 11 foundation with a complete REST API implementation. The endpoints integrate seamlessly with existing models and schemas, the tests provide good coverage, and the CI/CD pipeline is fully automated. The assignment demonstrates solid understanding of:
- REST API design principles
- Database integration with ORMs
- Automated testing and CI/CD
- Docker containerization
- Security practices (password hashing, error handling)

The application is now ready for Module 13's frontend implementation.
